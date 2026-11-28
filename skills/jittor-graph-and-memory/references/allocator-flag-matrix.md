# 分配器开关矩阵与存储别名诊断

定位切片、view 别名、holder 重绑定或多线程引发的存储损坏时：

## 诊断顺序
- 固定数据与最小读写序列，分别比较默认、SFRL、NFEF、temporary、stat allocator 配置；关闭某分配器后不再复现只用于归因，不等于修复。
- 输入须包含真实算子输出：直接 `jt.array` 可能始终走 CPU allocator，绕过执行器分配路径。
- 覆盖 basic view、高级索引 copy、输入先释放、输出先释放与共享 holder 重绑定；用独立 NumPy 数组保存期望值，避免从已被污染的 Var 构造答案。
- 异步执行时 storage 存活期必须覆盖消费者；同步、GC 与 `.numpy()` 都会改变竞态窗口。

## 维护中的诊断探针
- [probe_allocator_matrix.py](https://github.com/Jittor/jittor/blob/2.0-refactor/tools/probes/probe_allocator_matrix.py)：输出各配置 getitem/setitem 错误计数；按可用性选 CPU/CUDA，不可只看退出码，须逐行核对设备与 `bad` 数量。
- [probe_shared_param_threads.py](https://github.com/Jittor/jittor/blob/2.0-refactor/tools/probes/probe_shared_param_threads.py)：CUDA 并发崩溃复现，只收集线程异常无数值 oracle；`OK` 仅代表本轮未观察到崩溃。

探针须在隔离环境加外部超时运行；确认缺陷后在 `tests/mem/` 补充确定性数据、最终值检查与有界线程退出的回归测试，不以探针输出代替回归。
