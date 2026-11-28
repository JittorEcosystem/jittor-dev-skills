---
name: jittor-cuda-graph-and-async
description: 验证 CUDA Graph 捕获/回放（graph_replay、capture_step、jt.graphed_module）与 async_execution 异步流水线并发交互的正确性、跨线程流交接与生命周期安全。
---

# CUDA Graph 与异步流水线验收

## 何时使用 / 何时不用
- **使用**：修改 `src/runtime/graph_capture.*`、`src/runtime/async_exec.*`、`src/core/exec_runner.cc`、`python/jittor/_runtime/{graph_replay,step_capture,graphed_module}.py` 或 `ComputeHandoff` / `BackendStream` 同步逻辑。
- **不用**：普通静态算子数值误差（用 [jittor-parity-and-semantics](../jittor-parity-and-semantics/SKILL.md)）；无图捕获的多卡集合通信（用 [jittor-device-and-distributed](../jittor-device-and-distributed/SKILL.md)）。

## 1. 必查高频陷阱清单

| 风险点 | 典型症状 | 必须验证的防线 |
| --- | --- | --- |
| 捕获期录制全局跨线程事件 | `bfloat16` + `async_execution=1` 下报 `cudaStreamWaitEvent(cudaErrorInvalidValue)` | `ComputeHandoffScope` 在 `graph_capture_active()` 时禁止录制全局 handoff 事件；`graph_launch` 与 `try_stage_cuda_step_inputs` / `try_snapshot_cuda_step_output` 补齐 `backend_compute_stream_acquire` / `release` |
| 静态缓冲回填触发 `saved_storage_readers` | 回放反向图悄悄读上一步过期梯度，无报错但梯度错 | `_stage_buffers` 回退路径使用不触发 `saved_storage_readers` 的 `_copy_into_async` + `_copy_wait`，并用多步随机输入对拍 eager 梯度 |
| 多输出动态 `grad_mask` 未重录前向 | 新增未求导分支开始求导时中间张量被融合消除 | 先对部分输出求导、再对全部输出求导，验证主动释放并重录前向图且梯度与 eager 一致 |
| 过期 `retain_graph` / `invalidate()` 后反向 | 静默复用已被后续前向覆写的静态缓冲 | 校验 `cap.invalidated` 与 `call_id != call_seq`，过期反向必须立即抛出 `RuntimeError` |
| 异步 worker 唤醒丢失或异常可见性 | 间歇挂死或异步错误未在下次同步抛出 | `worker_sleeping`/`waiters` 严格在 `worker->mutex` 内读写；`error_pending` 先于 `async_exec_inflight.store(0, release)` 写入 |
| `os.fork()` / `jt.gc()` 遇在途异步批次 | 子进程继承锁状态或主进程断言失败 | 开启 `async_execution=1` + 小 `auto_flush_ops`，多轮交错 `fork`、`gc` 与人为抛错后的恢复 |

## 2. 最小验收矩阵

1. **异步 × 捕获交叉训练对拍**：在 `async_execution=1` 与 `async_execution=0` 两侧分别跑 `float32` 和 `bfloat16` 的前向 + 反向 + `AdamW`/`SGD` 多步训练（含外部 `loss.item()`），逐张量对拍 eager。
2. **显式证明图重放与异步真实生效**：
   - 图捕获侧断言 `fwd_graph > 0`、`bwd_graph > 0`、`refused == []`；
   - 异步侧断言 `jt.core.async_exec_batches()` 实际递增，防静默退化回主线程。
3. **显存不泄漏**：多次 `reset()` / 销毁包装对象并 `gc.collect()` + `jt.gc()` 后断言设备显存稳定。
4. **回归与双模式编译**：跑 `tests/backends/cuda/test_graphed_module.py`、`tests/core/test_graph_replay.py`、`tests/core/test_step_capture.py`、`tests/runtime/test_async_execution.py` 与 `tests/structure`，并验证修改的 C++ 文件在 CUDA 与 CPU-only 双模式下零警告通过。
