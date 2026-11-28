---
name: jittor-external-kernels
description: 开发或审查 Triton、TileLang、TVM-FFI 与 ExternalKernelOp 等原生外部内核接入，确保零 Python 回调原生发射、无 PyTorch 隐式依赖、C ABI 精确对齐及异步/图捕获兼容。
---

# 原生外部内核集成与验收（Triton / TileLang / TVM-FFI）

## 何时使用 / 何时不用
- **使用**：改动 `python/jittor/kernels/`、`compat/triton/`、`src/ops/composite/{cuda_launch_op,tvm_ffi_launch_op,external_kernel_op}.*`、`src/bindings/pyjt/kernel_func.*` 或外部内核双语文档。
- **不用**：Jittor 内建融合 JIT 算子（用 [jittor-core-and-build](../jittor-core-and-build/SKILL.md)）；常规 CUDA 库算子调优（用 [jittor-performance-engineering](../jittor-performance-engineering/SKILL.md)）。

## 1. 架构与 ABI 核对清单

1. **Triton 零 PyTorch 依赖**：
   - 编译经上游 `triton.compile(ASTSource, target=GPUTarget(...))` 与 Jittor 自有驱动封装，不依赖 `triton.runtime.driver.active`；必须在**拦截全部 `import torch` 的独立子进程**中验证编译、前向与反向；
   - `global_scratch` / `profile_scratch` 经 `runtime_executor().alloc_temp(...)` 对齐分配，不调用 PyTorch 分配器。
2. **零回调原生发射与 C ABI 对齐**：
   - 热路径经一等 C++ 图算子（`CudaLaunchOp` 直接 `cuLaunchKernel`、`TvmFfiLaunchOp` 直接 `TVMFFIFunctionCall` + 栈上零拷贝 `DLTensor`/`TVMFFIAny`）在 `BackendStreamKind::Compute` 上发射，零 GIL、零 `nvcc` 包装重编、零逐次 `exported.so` 重编；
   - 接入外部 C ABI（如 `tvm_ffi`）时逐字段核对头文件结构体大小、偏移及错误类型码（如 `kTVMFFIError`），并同时兼容冷编译 `Executable` 与热缓存 `tvm_ffi.Module`。
3. **回调路径与边界全覆盖**：
   - Python 回调失败时提取并完整透传原始异常类型与消息，清空异常状态且无泄漏；
   - DLPack 导出按需延迟创建，退出发射作用域立即失效防悬垂访问；
   - 覆盖 0 输入核、标量 `int` 与可调用 grid（含展开 `constexpr`/`num_warps`/`num_stages`）、`BoundOutput`（`infer_shape` 注册 `order_after_readers` + `run()` 校验地址绑定与不重叠）与 `@triton.autotune`（在 `jt.no_grad()` 下用 detached clone 隔离计时，绝不改写原输入）。

## 2. 必跑验证矩阵

- **原生外部核测试**：`tests/runtime/test_external_kernel.py`、`tests/backends/cuda/test_native_kernel_compilers.py`（覆盖无 `torch` 子进程、0 输入、标量 grid、异常透传、`@triton.autotune`、TileLang fp32/fp16/bf16 + `BoundOutput`）。
- **并发与图捕获**：显式断言 `async_exec_batches()` 增长（工作线程上下文切换安全）以及 `jt.graph_replay` / `jt.capture_step`（含 `jt.Function` 前反向）一致。
- **Torch 前端与双模式编译**：`JITTOR_TORCH_SHIM=1` 下跑 `compat/tests/torch/test_native_kernel_frontend.py` 与 `compat/tests/triton/`；全部新增/改动 `.cc` 在 CUDA 与 CPU-only 双模式通过 `-Wall -Werror`；同步 `docs/notes/runtime/external-kernels.{md,en.md}` 与 `MANIFEST.in`。
- **微秒级延迟基准**：同卡同核对比单次调用延迟（warmup ≥30、reps ≥300 取 3 轮中位数）。
