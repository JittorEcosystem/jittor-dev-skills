---
name: cuda-graph-and-async-verification
description: 验证 CUDA Graph 捕获/回放（graph_replay、capture_step、分层图捕获）与 async_execution 异步流水线并发交互的正确性、流交接与生命周期安全。
---

# CUDA Graph 与异步流水线验证

修改图捕获（`src/runtime/graph_capture.*`、`python/jittor/_runtime/graph_replay.py`、
`step_capture.py`）、异步执行器（`src/runtime/async_exec.*`）或跨线程流交接
（`ComputeHandoffScope`、`BackendStream`）时，用本清单拦截最隐蔽的流序与生命周期缺陷。

## 1. 必查高频陷阱

| 风险点 | 典型症状 | 必测验证 |
| --- | --- | --- |
| 捕获期间录制全局跨线程事件 | `bfloat16` + `async_execution=1` 下报 `cudaStreamWaitEvent(cudaErrorInvalidValue)` | `ComputeHandoffScope` 在 `graph_capture_active()` 时不得录制全局 handoff 事件；`graph_launch` 与 step staging/snapshot 结束后补齐 `backend_compute_stream_release` |
| 静态缓冲回填触发 `saved_storage_readers` | 回放反向图悄悄读上一步过期梯度，不报错但数值错 | 回填静态输入/梯度缓冲时走不触发 `saved_storage_readers` 的异步拷贝路径，并用多步随机输入对拍 eager 梯度 |
| 多输出动态 `grad_mask` 未重录前向 | 新增未求导分支开始求导时缺失中间张量 | 对多输出模块先只对部分输出求导、再对全部输出求导，核对前向图重录且梯度与 eager 一致 |
| 过期 `retain_graph` / `invalidate()` 后反向 | 静默复用已被覆写的静态缓冲 | 验证失效或前向覆写后再次反向必须显式抛出 `RuntimeError` |
| 异步 worker 唤醒丢失或异常吞没 | 间歇挂死或异常未在下次同步抛出 | 检查 `worker_sleeping` / `waiters` 在 `worker->mutex` 内读写；`error_pending` 先于 `async_exec_inflight.store(0, release)` 写入 |
| `os.fork()` / `jt.gc()` 遇在途异步批次 | 子进程继承锁状态或主进程断言失败 | 开启 `async_execution=1` 与小 `auto_flush_ops`，多轮交错执行 `fork`、`gc` 与人为抛错后的恢复 |

## 2. 最小验证矩阵

1. **异步 + 捕获交叉测试**：默认 `async_execution=1` 与 `async_execution=0` 两侧分别运行
   `float32` 和 `bfloat16` 的前向 + 反向 + 优化器多步训练（至少 5 步），并与 eager 逐张量对拍。
2. **显式确认图与异步真的生效**：
   - 捕获侧检查重放计数增长且 `refused == []`；
   - 异步侧检查 `jt.core.async_exec_batches()` 实际递增，避免退化回主线程同步造成假绿。
3. **显存与释放检查**：多次 `reset()` / 销毁包装对象并 `gc.collect()` + `jt.gc()` 后，确认设备显存不持续增长。
4. **结构与双模式编译**：`src/` 改动须同时通过 CUDA 与 CPU-only 宏编译检查，并跑 `tests/core/test_graph_replay.py`、
   `tests/core/test_step_capture.py`、`tests/runtime/test_async_execution.py` 与 `tests/structure`。
