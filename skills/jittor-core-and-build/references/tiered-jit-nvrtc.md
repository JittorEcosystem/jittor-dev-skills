# Tier-0 元算子、分层异步编译与进程内 NVRTC 验坑清单

修改 `src/runtime/tier0_ops.*`、`backends/cuda/runtime/tier0_cuda.cu`、`src/codegen/nvrtc_compiler.*`
或 `src/utils/jit_cache_map.h` 时，必须逐项核对下列安全与正确性边界：

## 1. 并发与死锁红线
- **后台晋升并发写安全**：`JT_JIT_TIER=auto` 的后台编译线程与主线程并发写入 `jit_fused_ops` / `jit_ops` / `jit_key_mapper` 时，必须走锁内写入 `jit_cache_map::set` 与锁内值拷贝 `find_copy`，绝不在解锁后解引用可能因 rehash/evict 失效的指针；后台任务快照不得携带任何 `Op*`/`Var*` 裸指针，并注册 `register_cleanup_callback` 与 `pthread_atfork`。
- **CUPTI `jt.profile()` AB-BA 死锁防护**：调用 `cuModuleLoadDataEx` / `cuModuleGetFunction` 及 `step_trace_active()` 下的 `cuLaunchKernel` 外层须保持 `GILReleaseScope`；`step_trace_active()` 时 Tier-0 放行至 Tier-1。
- **CUDA Graph 捕获兼容**：`parallel_compiler` 主线程回填阶段预加载 `CUmodule`（`nvrtc_preload_kernel`）；若录制期间遇未加载模块，通过 `graph_capture_refuse(..., true)` 可重试拒绝，不得在捕获流上加载模块。

## 2. 数值与内存边界
- **NVRTC 缓存复用防越界**：标量/广播输入角色 `var_role` 必须仅由与 `jit_key` 一一对应的 DAG 结构决定，禁止依赖首次运行时的具体 shape（防止 `[1]` 编译后复用至 `[N]` 发生越界读）。
- **整数与布尔边界**：`bool` 算术输出原始字节严格保持 `0`/`1`；CPU Tier-0 `float64` `round_int/floor_int/ceil_int` 不可窄化为 `float32`；消除 `INT_MIN` 取负/绝对值与整数规约有符号溢出 UB；`tier0_cuda.cu` 编译时剥离 `--use_fast_math` 保持严格 IEEE 对齐。
- **别名与临时显存上限**：`tier0_try_execute_fused` 同时按 `mem_ptr` 与 `(allocator, allocation)` 检出 `reuse_dying_inputs` 别名并用 RAII `TempVarGuard` 恢复；超过中间临时显存上限自动回退 Tier-1/NVRTC。

## 3. 必跑验证矩阵
- 3 种模式（`JT_JIT_TIER=1 JT_USE_NVRTC=1`、`JT_JIT_TIER=0 JT_USE_NVRTC=0`、`JT_JIT_TIER=auto JT_USE_NVRTC=1`）下跑 `tests/codegen/test_tiered_jit_and_nvrtc.py`、`tests/core/test_fuser.py`、`tests/autograd/test_grad.py`、`tests/nn/test_norm.py`、`tests/backends/cuda/test_cuda_kernel_math_policy.py` 与 `tests/codegen/test_jit_cache_map_asan.py`。
- 验证 `nvrtc_compiler.cc` 与 `tier0_ops.cc` 零构建期 CUDA/NVRTC 头文件依赖（CPU-only `-Wall -Werror` 零告警）。
