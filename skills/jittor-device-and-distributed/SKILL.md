---
name: jittor-device-and-distributed
description: 修改多卡设备切换、跨卡复制、MPI/NCCL 集合通信、rendezvous、Native FSDP 或 CUDA 负向失败路径时，验证真实 rank/设备指针归属、通信数值、生命周期与完整故障清理。
---

# 多卡设备、分布式通信（MPI/NCCL/FSDP）与负向路径验收

## 何时使用 / 何时不用
- **使用**：改动 `backends/comm/{mpi,nccl}/`、`python/jittor/distributed/`、`compat/fsdp2/`、多卡设备切换/事件/跨卡分配器，或测试 CUDA 编译/加载/rendezvous 失败路径。
- **不用**：Ascend NPU / ACL / HCCL 专属开发与多卡同步（用 [jittor-ascend-acl](../jittor-ascend-acl/SKILL.md)）；单卡 CUDA Graph 与 `async_exec`（用 [jittor-cuda-graph-and-async](../jittor-cuda-graph-and-async/SKILL.md)）。

## 1. 协议隔离与初始化红线
- 区分 MPI、无 MPI 的 NCCL launcher 与 HCCL；记录全部 rank 的来源、设备、WORLD/subgroup 与实际 backend，单 rank 快捷路径不能证明通信库真实执行。
- 首次编译串行准备；通信初始化须所有 rank 共同参与，不得持编译锁等待 peer；`JT_NCCL_WORLD_SIZE` 配置与 MPI 构建模式分开验证。
- 缺失 peer 测试须显式触发 `compile_extern.setup_nccl()` 并使用独立 rendezvous 文件/端口（仅 `import jittor` 可能不触发 lazy 初始化）。

## 2. 数值、顺序、生命周期与重叠口径
- 按 rank/iteration 构造独立参考，覆盖 `all_reduce`/`all_gather`/`broadcast`/`reduce`，验证 dtype、shape、finite 与全部 rank 结果；通信前后均由设备算子生产/消费，避免每轮主机读回掩盖竞态。
- NCCL group 的 join/event 必须在 `ncclGroupEnd` 之后，延迟 join 必须持有输入/输出 storage；WORLD 与 subgroup 分别覆盖。
- 修改进程状态时只写唯一所有者并验证全部读取视图自动跟随。
- 通信/计算重叠分析须按 `(device, context, stream)` 分组取时间区间并集，不得简单相加各事件时长。

## 3. 工具与延伸参考（按需读取）
- 集合通信独立对拍工具：[collective_oracle.py](https://github.com/Jittor/jittor/blob/2.0-refactor/tools/distributed/native_fsdp/collective_oracle.py)
- Native FSDP 两机/双卡训练对拍、fresh-launch 恢复与 BF16 校准协议：[native-fsdp.md](references/native-fsdp.md)
- 多卡指针/事件归属校验与 CUDA 负向失败路径清理清单：[multi-device-and-negative-paths.md](references/multi-device-and-negative-paths.md)
