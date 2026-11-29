---
name: jittor-performance-engineering
description: 开展核心算子、主机调度、JIT 冷编译与 CUDA/ACL 内核性能优化及公平跨框架测速，建立“开关 → 生成源码/指令 → 数值正确 → 真实收益”的完整证据链。
---

# 性能诊断、CUDA 内核调优与公平对拍

## 何时使用 / 何时不用
- **使用**：定位构图/规划/主机派发/访存/归约/库选择/冷编译瓶颈、验证 codegen 与 CUDA 核优化是否真实生效、或执行 Jittor vs PyTorch 公平测速。
- **不用**：尚未证明前向/反向数值正确（先走 [jittor-parity-and-semantics](../jittor-parity-and-semantics/SKILL.md)）；单仓下游专属模型基准（在对应 `JittorEcosystem` 仓执行）。

## 1. 核心性能工程红线

1. **正确性先于速度**：数值、梯度或静默 CPU fallback 优先修复，绝不把减少必要检查换来的提速算作收益。
2. **口径与缓存隔离**：独立 worktree + 独立编译缓存（绝不与单测共享缓存）+ 串行预热 + 同一硬件交替 A/B；保留全部输出与梯度直到显式设备同步，避免延迟执行把计算裁掉。
3. **四段分开计量**：进程启动/冷编译、纯 Python 构图（`auto_flush_ops=0`）、单算子/kernel 延迟、端到端吞吐与显存峰值分开报告；记账优化先用存活数/遍历数/分配数增量证明机制生效。
4. **工具位置**：通用诊断、基准套件与探针统一维护在 [JittorEcosystem/jittor-benchmark](https://github.com/JittorEcosystem/jittor-benchmark) 的 [benchmarks/profiling](https://github.com/JittorEcosystem/jittor-benchmark/blob/main/benchmarks/profiling/README.md) 与 [benchmarks/torch_compat](https://github.com/JittorEcosystem/jittor-benchmark/blob/main/benchmarks/torch_compat/README.md)（通过 `JITTOR_ROOT` 指向待测主仓），结果留在 `$JITTOR_LAB_ROOT` / `$BENCH_STATE_ROOT`，结论写入 GitHub issue/PR。

## 2. ACL 数值探针与混合 CPU 前缀重放诊断
- 通用探针位于 `jittor-benchmark` 的 `benchmarks/profiling/`（`probe_acl_arg_reduce.py`、`probe_acl_vector_norm.py`、`probe_tensor_ne_identity.py`、`probe_acl_linear.py`），加 `--require-exact` / `--require-match` 将不匹配转为非零退出，检查 `passed`/`reference_matched`、设备驻留与 fallback 计数。
- 混合 CPU 前缀自动重放需核对报告中的 `device_graph_host_prefix` 与 `host_prefix_retained_bytes`，验证前缀重算、边界地址迁移释放与非纯算子拒绝录图，不用全设备图旧用例替代。
- 异构 CPU 固定 `taskset` 同核预算对照的同时保留默认配置，完整前向预热，不挑最快的前几个样本。

## 3. 延伸参考（按需读取）
- Jittor vs PyTorch 三组公平测速口径：[fair-benchmarking.md](references/fair-benchmarking.md)
- Codegen 生效证明、CUDA 库算法选择证明与归约策略对比：[cuda-kernel-proofs.md](references/cuda-kernel-proofs.md)
- 逐元素带宽 Roofline 与单核冷编译分阶段拆解：[roofline-and-cold-profile.md](references/roofline-and-cold-profile.md)
