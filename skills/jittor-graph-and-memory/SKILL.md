---
name: jittor-graph-and-memory
description: 修改图节点、存活性、NodePool Slab 池、StorageVersion、分配器别名、GIL 等待或进程全局状态注册时，构造可辨识的属性测试、allocator 矩阵与防挂死回归。
---

# 图不变量、内存池、GIL 与全局状态验收

## 何时使用 / 何时不用
- **使用**：改动 `src/core/{node,var,op,var_holder,exec_plan,fuser,node_pool,storage_version}.*`、`src/mem/`、`src/runtime/holder_state.*`，或定位切片/别名内存损坏、GIL 挂死与全局 hook 泄漏。
- **不用**：CUDA Graph 捕获与 `async_exec` 流交接（用 [jittor-cuda-graph-and-async](../jittor-cuda-graph-and-async/SKILL.md)）；算子数值公式核对（用 [jittor-parity-and-semantics](../jittor-parity-and-semantics/SKILL.md)）。

## 1. 图与执行器属性测试原则

用小型合成图覆盖链、分叉、汇合、控制依赖、共享 view 与删除顺序，而非只靠单个大模型：

- **独立期望与前后增量**：期望值从独立关系计算，不调被测实现自证；存活数、分配数和遍历次数使用前后增量，避免被进程全局绝对值污染。
- **显式记录取代从图反推**：在关系产生处写入事实（并明确所有者、更新点、失效点与对象释放后行为），不要把昂贵遍历换成永不失效的缓存；验证记录字段不强持有整张图、销毁后存活增量归零。
- **遍历嵌套与零遍历断言**：嵌套遍历须保持外层标记；声称无遍历的查询须断言 `TraversalEpoch` / `tflag_count` 增量为零。
- **NodePool / StorageVersion / 生命周期**：覆盖满池溢出回退 heap、进程退出/析构顺序、别名与非别名阴性对照、重绑定、停止梯度与优化器更新交错。
- **三层落点**：C++ 底层属性写进 `src/tests/`（经 `tests/codegen/test_jit_tests.py` 自动接入 CPU 门禁），Python 行为写进 `tests/core/`，源码契约写进 `tests/structure/`（绝不用结构扫描代替真实执行）。

## 2. 延伸参考（按需读取）
- 切片、别名、重绑定与多线程存储故障的 allocator 开关矩阵与探针：[allocator-flag-matrix.md](references/allocator-flag-matrix.md)
- 诊断持有 GIL 的挂死、编译锁与有界等待：[gil-and-hangs.md](references/gil-and-hangs.md)
- 可撤销的进程全局状态、显式启用、嵌套恢复与 hooks 隔离：[process-global-state.md](references/process-global-state.md)
