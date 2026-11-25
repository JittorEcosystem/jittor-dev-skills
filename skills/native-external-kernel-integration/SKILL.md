---
name: native-external-kernel-integration
description: 开发或审查 Triton、TileLang、TVM-FFI 与 ExternalKernelOp 等外部内核接入，确保零 Python 回调原生发射、无 PyTorch 隐式依赖、ABI 精确对齐及异步/图捕获兼容。
---

# 原生外部内核集成与验证

修改 `python/jittor/kernels/`、`src/bindings/pyjt/kernel_func.*`、`src/ops/composite/external_kernel_op.*`
或原生发射算子时，按本清单验收正确性、零额外依赖与低开销发射。

## 1. 架构与 ABI 核对清单

1. **避免隐式 PyTorch 依赖**：
   - 原生 Triton 编译与发射路径必须能在**无 `torch` 独立子进程**（拦截 `import torch`）下完整编译、运行与反向；
   - 全局 scratch 内存应通过 `runtime_executor().alloc_temp(...)` 由 Jittor 自身分配器提供，不调用 PyTorch 分配器。
2. **零回调原生发射与 C ABI 精确对齐**：
   - 热路径直接经 C++ 图算子在 `BackendStreamKind::Compute` 流上通过驱动/C ABI（如 `cuLaunchKernel`、`TVMFFIFunctionCall`）发射，避免每次调用重取 GIL、经 `jt.code` 调 `nvcc` 重编包装或重编 `exported.so`；
   - 对接第三方 C ABI（如 TVM-FFI `TVMFFIAny` / `TVMFFIObject` / `TVMFFIErrorCell`）时，逐字段对照目标头文件核验结构体大小、偏移和错误类型码。
3. **回调路径安全与错误保真**：
   - Python 回调失败时必须完整提取并透传原始异常类型与消息，清空 Python 异常状态且无引用泄漏；
   - DLPack 导出按需延迟创建，退出发射作用域后立即失效以防悬垂访问。
4. **边界场景全覆盖**：
   - 0 输入核（按 `backend` 与 `current_device()` 推断设备放置）；
   - 标量 `int` grid 与可调用 grid（含展开的 `constexpr` / `num_warps` / `num_stages`）；
   - `BoundOutput` 原地写输出（`infer_shape` 注册 `order_after_readers`，`run()` 校验地址绑定与不重叠）；
   - `@triton.autotune` 必须在 `jt.no_grad()` 下用 detached clone 隔离计时，绝不修改用户原输入或污染 autograd 图。

## 2. 必跑验证

- **功能与边界**：`tests/runtime/test_external_kernel.py`、`tests/backends/cuda/test_native_kernel_compilers.py`
  （含无 `torch` 子进程测试、0 输入、标量 grid、异常透传、多 dtype、autotune 与 `BoundOutput`）。
- **并发与图捕获**：显式验证 `async_exec_batches()` 增长（异步工作线程安全切换 `CUcontext`）以及
  `jt.graph_replay` / `jt.capture_step`（含 `jt.Function` 前反向）数值一致。
- **前端兼容与双模式编译**：`JITTOR_TORCH_SHIM=1` 下跑 `compat/tests/torch/test_native_kernel_frontend.py`
  与 `compat/tests/triton/`；所有新增/修改 `.cc` 文件在 CUDA 与 CPU-only 双模式下 `-Wall -Werror` 零告警，
  并同步更新双语文档 `docs/notes/runtime/external-kernels.{md,en.md}` 与 `MANIFEST.in`。
- **延迟基准**：与基线在同卡同 CPU 核对比单次调用微秒级延迟（warmup 后 ≥300 reps 取中位数）。
