# Jittor Development Skills

Jittor 与 JittorEcosystem 的可复用开发、调试和验证技能。
本仓库维护操作知识；各项目自己的 `AGENTS.md` 维护该项目规则。

## 使用方式

```bash
export JITTOR_LAB_ROOT="${JITTOR_LAB_ROOT:-$(cd .. && pwd)/jittor-lab}"
mkdir -p "$JITTOR_LAB_ROOT"
git clone git@github.com:JittorEcosystem/jittor-dev-skills.git "$JITTOR_LAB_ROOT/jittor-dev-skills"
```

先阅读目标项目的 `AGENTS.md`，再按下列目录选择技能。技能中的相对命令从
**相应的 Jittor 主仓或下游仓库根目录**执行。工具随各项目源码维护，技能链接到
对应实现。

这些技能面向 Jittor `2.0-refactor`。迁移来源为提交
`151a1a7b4457757e5c078f636cb0d5630f39c7c3` 的 `agent/`；后续修改通过 Git 历史追踪。
同步技能与目标源码后核对工具参数；技能存在不代表某项硬件或下游库已经验收。

## 环境与验收

- [isolated-validation](skills/isolated-validation/SKILL.md)：隔离源码、wheel、worktree 与缓存，核对实际导入来源。
- [verifying-a-gate-actually-ran](skills/verifying-a-gate-actually-ran/SKILL.md)：核对收集集、执行结论、skip 和基线差异。
- [gate-tier-budget](skills/gate-tier-budget/SKILL.md)：维护 core/smoke/full 的选择和算术预算。
- [codebase-wide-fix-as-rule](skills/codebase-wide-fix-as-rule/SKILL.md)：把同族缺陷变成有负向验证的结构规则。
- [pure-code-motion-refactor](skills/pure-code-motion-refactor/SKILL.md)：检查搬移的代码、导出、初始化与调用路径。

## 核心、构建与运行时

- [jittor-build-change-verification](skills/jittor-build-change-verification/SKILL.md)：核心重编、配置能力、缓存与导入成本。
- [jittor-pyjt-bindings](skills/jittor-pyjt-bindings/SKILL.md)：绑定生成、类型转换与对象生命周期。
- [jit-compile-failure-attribution](skills/jit-compile-failure-attribution/SKILL.md)：JIT 编译错误的真实算子归属。
- [core-invariant-property-tests](skills/core-invariant-property-tests/SKILL.md)：图关系、显式记录、遍历与生命周期不变量。
- [jittor-allocator-flag-matrix](skills/jittor-allocator-flag-matrix/SKILL.md)：分配器与并发存储问题诊断。
- [process-global-state-and-optin](skills/process-global-state-and-optin/SKILL.md)：可撤销的全局状态、注册和 hooks。
- [hang-that-holds-the-gil](skills/hang-that-holds-the-gil/SKILL.md)：有界等待、GIL 与挂死定位。

## 数值与 Torch 兼容语义

- [jittor-op-parity-oracle](skills/jittor-op-parity-oracle/SKILL.md)：独立前向/梯度参考、输入污染与反向图查询。
- [optimizer-semantics-diffing](skills/optimizer-semantics-diffing/SKILL.md)：多步更新、梯度累积、裁剪与参数组。
- [torch-checkpoint-stride-oracle](skills/torch-checkpoint-stride-oracle/SKILL.md)：checkpoint 的 storage、stride、别名和 dtype。
- [torch-api-cohort-promotion](skills/torch-api-cohort-promotion/SKILL.md)：一族 compat API 的实现归属和对象身份。
- [torch-shim-noop-audit](skills/torch-shim-noop-audit/SKILL.md)：区分真实行为、合法 identity 和空操作。
- [downstream-library-adaptation](skills/downstream-library-adaptation/SKILL.md)：核心、compat 与独立生态仓库的问题分流。

## 设备与通信

- [multi-device-verification](skills/multi-device-verification/SKILL.md)：多卡指针、分配器和事件设备归属。
- [jittor-distributed-verification](skills/jittor-distributed-verification/SKILL.md)：MPI/NCCL、rendezvous 与 Native FSDP 验收。
- [hccl-on-device-verification](skills/hccl-on-device-verification/SKILL.md)：真实 Ascend 多卡通信与同步策略。
- [acl-host-syntax-check](skills/acl-host-syntax-check/SKILL.md)：无 CANN 主机上的 ACL TU 与 launcher ABI 检查。
- [static-launch-equivalence](skills/static-launch-equivalence/SKILL.md)：设备调用包装重构的静态证明边界。
- [cuda-negative-path-verification](skills/cuda-negative-path-verification/SKILL.md)：真正执行 CUDA 负向路径并清理 worker。

## 性能与生成代码

- [jittor-performance-profiling](skills/jittor-performance-profiling/SKILL.md)：构图、规划、执行、ACL 数值探针与混合 CPU 前缀重放诊断。
- [jittor-single-kernel-cold-profile](skills/jittor-single-kernel-cold-profile/SKILL.md)：合成单核的冷编译分阶段计时。
- [codegen-optimization-in-effect](skills/codegen-optimization-in-effect/SKILL.md)：源码、机器指令与实际收益的证据链。
- [cuda-elementwise-bandwidth-roofline](skills/cuda-elementwise-bandwidth-roofline/SKILL.md)：逐元素流量、copy 带宽与 profiler 归因。
- [cuda-reduction-strategy-comparison](skills/cuda-reduction-strategy-comparison/SKILL.md)：同一实际 kernel 的归约正确性与性能。
- [cuda-backend-choice-proof](skills/cuda-backend-choice-proof/SKILL.md)：CUDA 库算法、精度与缓存键的命中证据。

## 生态库建仓与维护

- [downstream-repo-bootstrap](skills/downstream-repo-bootstrap/SKILL.md)：新建下游仓库的命名、目录、版本锁、官方测试、功能与芯片支持表和首版验收。
- [ecosystem-repo-change-workflow](skills/ecosystem-repo-change-workflow/SKILL.md)：下游仓库从改动、证据到 PR、合并与 re-pin 的完整流程，含 PR 描述模板。

下游库的固定版本、adapter、官方测试、教程、基准和功能/芯片支持表由
[JittorEcosystem](https://github.com/JittorEcosystem) 对应仓库维护。
