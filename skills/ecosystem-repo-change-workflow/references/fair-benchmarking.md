# 公平性能对拍口径（Jittor vs PyTorch）

适用于主仓性能 PR 与 `JittorEcosystem` 下游仓基准验收。所有性能结论均以**同规格正确性证据**为前提；
存在数值、梯度或设备回退缺陷时，先修正确性，不把错误结果计为性能收益。

## 1. 硬件、环境与统计口径

- **同硬件配对**：同一块物理 GPU/NPU、相同 CPU 亲和性（`taskset`）、相同内存/显存分配策略、相同进程隔离。
- **同精度与开关**：明确声明 `dtype`（默认对比通常含 `float32`，低精度另列）、显式记录 TF32 / cuDNN TF32 /
  `cuda_kernel_math` 状态，两侧保持一致。
- **缓存与预热**：单测与 benchmark 不共享编译缓存；基线与候选各自串行预热并完成设备同步（如 `jt.sync_all(True)` /
  `torch.cuda.synchronize()`），禁止把首次编译时间混入稳态，也禁止省略输出/梯度保留导致延迟执行被裁掉。
- **统计报告**：多次迭代取 **median** 与 **p90**（必要时附 min），同时报告绝对耗时（ms/µs）与明确方向的比值
  （例如 `base / after = 1.96x` 或 `J/T`，避免歧义）。
- **冷热分离**：涉及 JIT 编译或启动优化时，必须分别报告「清 `jit/` 后的冷启动耗时」与「预热后的稳态耗时」。

## 2. 跨框架三组必选对照

比较 Jittor 与原生 PyTorch 时，至少覆盖以下三组（参考解释器为独立原生 PyTorch 环境，不得加载 shim）：

| 对照组 | Jittor 侧 | PyTorch 侧 | 回答的问题 |
| --- | --- | --- | --- |
| 1 | 默认执行 | Eager | 默认开箱体验差距 |
| 2 | 默认执行 | `torch.compile` | 与 PyTorch 编译路径的常规差距 |
| 3 | 图重放 / 编译路径（如 `graph_replay` / `capture_step` / `graphed_module`） | `torch.compile` | 双方最强稳态路径的真实对决 |

关键核查项：
- **证明 `torch.compile` 真的编译生效**：确认实际走 Inductor / Triton 执行且无静默 graph break 或回退 eager；
- **禁止失真宣传**：不得只拿“Jittor 静态图重放 vs PyTorch eager”写成对 PyTorch 的总体加速比；
- **区分首次编译成本与稳态**：`torch.compile` 与 Jittor JIT 的首次编译开销单独列示，不相互隐藏。
