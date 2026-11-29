# CUDA 逐元素带宽 Roofline 与单核冷编译拆分

## 1. 逐元素带宽 Roofline 诊断
1. 用同设备超过 L2 容量的数组 copy 测真实可达 HBM 带宽，不用理论峰值替代实测上界，也不把 L2 带宽当 HBM 带宽。
2. 按实际外部读写字节算有效带宽，明确融合消除的中间量与读复用。
3. 先验数值再计时，区分 Jittor profiler rerun 次数、单 kernel 时间与真实端到端 timeline；按算子语义、shape/dtype 与执行次数对齐桶，不直接比对两框架 kernel 名。
4. profiler 空匹配或缺少目标事件时停止下结论；诊断脚本返回 0 不等于验收通过。

维护工具（位于 [JittorEcosystem/jittor-benchmark](https://github.com/JittorEcosystem/jittor-benchmark)，先查 `--help`，报告写至 `$JITTOR_LAB_ROOT` / `$BENCH_STATE_ROOT`）：
- [roofline_copy.py](https://github.com/JittorEcosystem/jittor-benchmark/blob/main/benchmarks/profiling/roofline/roofline_copy.py)：真实 CUDA copy 带宽参考
- [profile_step.py](https://github.com/JittorEcosystem/jittor-benchmark/blob/main/benchmarks/profiling/roofline/profile_step.py)：Jittor profiler / nsys 采样
- [profile_step_torch.py](https://github.com/JittorEcosystem/jittor-benchmark/blob/main/benchmarks/profiling/roofline/profile_step_torch.py)：独立原生 PyTorch 采样
- [classify.py](https://github.com/JittorEcosystem/jittor-benchmark/blob/main/benchmarks/profiling/roofline/classify.py)：对已有报告按语义分桶

## 2. 单核冷编译分阶段拆分
- [profile_single_kernel.py](https://github.com/JittorEcosystem/jittor-benchmark/blob/main/benchmarks/profiling/profile_single_kernel.py) 可拆分固定 C++ 模板的写入、编译、加载与调用耗时（`phases_seconds`），输出写至 lab。
- 合成模板写文件不等于 Jittor 真实 codegen 成本；推断真实 JIT 须另记录真实生成源码、编译命令、配置指纹与实际加载产物并交叉验证。
- 严格区分进程启动、导入、首次编译、动态加载、首次调用与热调用，绝不把预热后的数据标为 cold。
