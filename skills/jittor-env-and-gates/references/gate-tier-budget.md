# 门禁分层选择与算术预算维护

## 1. 唯一选择表与测量口径
- 唯一选择表在 [tiers.py](https://github.com/Jittor/jittor/blob/2.0-refactor/tests/_helpers/tiers.py)：`core` 是白名单（改完立跑），`smoke` 是黑名单（整树减 `SLOW_FILES`），`full` 为整树。
- 新增 `core` 条目必须附带实测秒数和所守的基本面，不能按文件行数估成本。
- 用实际门禁命令加 `--durations=0` 按文件聚合 setup/call/teardown；记录负载、CPU 配额、线程数、模式、编译并发与缓存温度。native 与 Torch 两种模式分别测。

## 2. 预算与并行原则
- [gate_budget_report.py](https://github.com/Jittor/jittor/blob/2.0-refactor/tools/gate_budget_report.py) 报告已测 CPU 预算，CUDA 需另行同口径实测；[test_gate_tiers.py](https://github.com/Jittor/jittor/blob/2.0-refactor/tests/structure/test_gate_tiers.py) 校验选择表。
- 算术下界为 `max(文件耗时总和 / workers, 最长文件耗时) + 启动成本`，双进程模式顺序相加；不断言墙上时钟。
- `--dist loadfile` 按文件分发；仅确实独立的生成用例考虑按用例分发。
- workers 与 OpenMP/BLAS 线程共同消耗配额，必须统一切分；首次 JIT 仍串行准备。
- 超预算时先定位真实瓶颈；路径重命名、过期推迟项与空选择集必须被结构测试拒绝。
