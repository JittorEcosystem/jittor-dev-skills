# Jittor Development Skills

Jittor 主仓（`Jittor/jittor`）与生态组织（`JittorEcosystem`）共享的可复用开发、调试、验证与协同技能库。
本仓库维护**跨仓可复用的操作方法**；各项目自己的 `AGENTS.md` 维护该仓库规则，且**目标项目 `AGENTS.md` 优先于共享技能**。

## 克隆与使用

```bash
export JITTOR_LAB_ROOT="${JITTOR_LAB_ROOT:-$(cd .. && pwd)/jittor-lab}"
mkdir -p "$JITTOR_LAB_ROOT"
git clone git@github.com:JittorEcosystem/jittor-dev-skills.git "$JITTOR_LAB_ROOT/jittor-dev-skills"
```

使用前先读目标项目的 `AGENTS.md` 与开发入口
（主仓见[开发与维护索引](https://github.com/Jittor/jittor/blob/2.0-refactor/docs/development/index.md)与
[源码架构](https://github.com/Jittor/jittor/blob/2.0-refactor/docs/development/source-architecture.md)）。
技能中的相对命令从**相应的 Jittor 主仓或下游仓库根目录**执行；工具随各自源码维护，技能存在不代表某项硬件或下游库已验收。

## 三仓协同职责一览

| 仓库层 | 负责内容 | PR 方向 |
| --- | --- | --- |
| `Jittor/jittor` | 核心计算、延迟图、JIT、后端及通用 `compat/` 语义 | 个人 fork → `Jittor/jittor:2.0-refactor`（由维护者合并） |
| `JittorEcosystem/jittor-*` | 逐库私有 adapter、`upstream/` 版本快照、官方测试与双语支持/验证页 | 本仓 `task/<slug>` → `main`（换 pin 必重跑证据） |
| `JittorEcosystem/jittor-dev-skills` | 跨仓可复用开发技能、通用模板参考与静态检查 | 本仓 `task/<slug>` → `main`（`python3 tools/check_skills.py`） |

## 按任务快速选技能（Decision Router）

| 你要做什么 | 推荐起手技能 | 适用仓库 |
| --- | --- | --- |
| 准备干净的 worktree、隔离缓存与包来源验证 | [isolated-validation](skills/isolated-validation/SKILL.md) | 跨仓 |
| 遇到下游库报错，判断该改核心、`compat/` 还是生态仓 | [downstream-library-adaptation](skills/downstream-library-adaptation/SKILL.md) + [cross-repo-ecosystem-collab](skills/cross-repo-ecosystem-collab/SKILL.md) | 跨仓 |
| 在 `JittorEcosystem/jittor-*` 改代码、取证、更新支持页并提 PR | [ecosystem-repo-change-workflow](skills/ecosystem-repo-change-workflow/SKILL.md) | 下游仓 |
| 在 `JittorEcosystem` 为新库建仓并做首版验收 | [downstream-repo-bootstrap](skills/downstream-repo-bootstrap/SKILL.md) | 下游仓 |
| 改 C++ 核心、构建指纹、缓存或 `pyjt` 绑定 | [jittor-build-change-verification](skills/jittor-build-change-verification/SKILL.md) + [core-invariant-property-tests](skills/core-invariant-property-tests/SKILL.md) | 主仓 |
| 改算子数值、梯度、优化器或 Torch 兼容语义 | [jittor-op-parity-oracle](skills/jittor-op-parity-oracle/SKILL.md) + [optimizer-semantics-diffing](skills/optimizer-semantics-diffing/SKILL.md) | 主仓 / 下游 |
| 改 CUDA Graph、异步流水线或外部核（Triton/TileLang） | [cuda-graph-and-async-verification](skills/cuda-graph-and-async-verification/SKILL.md) + [native-external-kernel-integration](skills/native-external-kernel-integration/SKILL.md) | 主仓 |
| 做性能分析、CUDA 核优化或公平跨框架测速 | [jittor-performance-profiling](skills/jittor-performance-profiling/SKILL.md) + [公平性能对拍口径](skills/ecosystem-repo-change-workflow/references/fair-benchmarking.md) | 跨仓 |
| 排查挂死/死锁、内存别名或多卡通信 | [hang-that-holds-the-gil](skills/hang-that-holds-the-gil/SKILL.md) + [jittor-allocator-flag-matrix](skills/jittor-allocator-flag-matrix/SKILL.md) + [multi-device-verification](skills/multi-device-verification/SKILL.md) | 主仓 |

---

## 全部技能目录（35 项）

### 1. 环境、门禁与重构纪律
- [isolated-validation](skills/isolated-validation/SKILL.md)：隔离源码、wheel、worktree 与缓存，核对实际导入来源。
- [verifying-a-gate-actually-ran](skills/verifying-a-gate-actually-ran/SKILL.md)：核对收集集、执行结论、skip 和基线差异。
- [gate-tier-budget](skills/gate-tier-budget/SKILL.md)：维护 core/smoke/full 的选择和算术预算。
- [codebase-wide-fix-as-rule](skills/codebase-wide-fix-as-rule/SKILL.md)：把同族缺陷变成有负向验证的结构规则。
- [pure-code-motion-refactor](skills/pure-code-motion-refactor/SKILL.md)：检查搬移的代码、导出、初始化与调用路径。

### 2. 核心、构建、异步与图捕获
- [jittor-build-change-verification](skills/jittor-build-change-verification/SKILL.md)：核心重编、配置能力、缓存与导入成本。
- [jittor-pyjt-bindings](skills/jittor-pyjt-bindings/SKILL.md)：绑定生成、类型转换与对象生命周期。
- [jit-compile-failure-attribution](skills/jit-compile-failure-attribution/SKILL.md)：JIT 编译错误的真实算子归属。
- [core-invariant-property-tests](skills/core-invariant-property-tests/SKILL.md)：图关系、显式记录、遍历与生命周期不变量。
- [jittor-allocator-flag-matrix](skills/jittor-allocator-flag-matrix/SKILL.md)：分配器与并发存储问题诊断。
- [process-global-state-and-optin](skills/process-global-state-and-optin/SKILL.md)：可撤销的全局状态、注册和 hooks。
- [hang-that-holds-the-gil](skills/hang-that-holds-the-gil/SKILL.md)：有界等待、GIL 与挂死定位。
- [cuda-graph-and-async-verification](skills/cuda-graph-and-async-verification/SKILL.md)：CUDA Graph 捕获/回放与 `async_execution` 异步流交接验证。
- [native-external-kernel-integration](skills/native-external-kernel-integration/SKILL.md)：Triton / TileLang / TVM-FFI 原生 C++ 发射与外部核契约验证。

### 3. 数值与 Torch 兼容语义
- [jittor-op-parity-oracle](skills/jittor-op-parity-oracle/SKILL.md)：独立前向/梯度参考、输入污染与反向图查询。
- [optimizer-semantics-diffing](skills/optimizer-semantics-diffing/SKILL.md)：多步更新、梯度累积、裁剪与参数组。
- [torch-checkpoint-stride-oracle](skills/torch-checkpoint-stride-oracle/SKILL.md)：checkpoint 的 storage、stride、别名和 dtype。
- [torch-api-cohort-promotion](skills/torch-api-cohort-promotion/SKILL.md)：一族 compat API 的实现归属和对象身份。
- [torch-shim-noop-audit](skills/torch-shim-noop-audit/SKILL.md)：区分真实行为、合法 identity 和空操作。

### 4. 设备与通信
- [multi-device-verification](skills/multi-device-verification/SKILL.md)：多卡指针、分配器和事件设备归属。
- [jittor-distributed-verification](skills/jittor-distributed-verification/SKILL.md)：MPI/NCCL、rendezvous 与 Native FSDP 验收。
- [hccl-on-device-verification](skills/hccl-on-device-verification/SKILL.md)：真实 Ascend 多卡通信与同步策略。
- [acl-host-syntax-check](skills/acl-host-syntax-check/SKILL.md)：无 CANN 主机上的 ACL TU 与 launcher ABI 检查。
- [static-launch-equivalence](skills/static-launch-equivalence/SKILL.md)：设备调用包装重构的静态证明边界。
- [cuda-negative-path-verification](skills/cuda-negative-path-verification/SKILL.md)：真正执行 CUDA 负向路径并清理 worker。

### 5. 性能与生成代码
- [jittor-performance-profiling](skills/jittor-performance-profiling/SKILL.md)：构图、规划、执行、ACL 数值探针与混合 CPU 前缀重放诊断。
- [jittor-single-kernel-cold-profile](skills/jittor-single-kernel-cold-profile/SKILL.md)：合成单核的冷编译分阶段计时。
- [codegen-optimization-in-effect](skills/codegen-optimization-in-effect/SKILL.md)：源码、机器指令与实际收益的证据链。
- [cuda-elementwise-bandwidth-roofline](skills/cuda-elementwise-bandwidth-roofline/SKILL.md)：逐元素流量、copy 带宽与 profiler 归因。
- [cuda-reduction-strategy-comparison](skills/cuda-reduction-strategy-comparison/SKILL.md)：同一实际 kernel 的归约正确性与性能。
- [cuda-backend-choice-proof](skills/cuda-backend-choice-proof/SKILL.md)：CUDA 库算法、精度与缓存键的命中证据。

### 6. JittorEcosystem 多仓协同、建仓与维护
- [downstream-library-adaptation](skills/downstream-library-adaptation/SKILL.md)：核心、`compat/` 与独立生态仓库的三行问题分流。
- [cross-repo-ecosystem-collab](skills/cross-repo-ecosystem-collab/SKILL.md)：主仓 Fork PR、下游 `compatibility.json` re-pin 与多仓并行协同闭环。
- [downstream-repo-bootstrap](skills/downstream-repo-bootstrap/SKILL.md)：新建下游仓库的命名、目录、版本锁、官方测试、支持表与首版验收。
- [ecosystem-repo-change-workflow](skills/ecosystem-repo-change-workflow/SKILL.md)：下游仓库从改动、分级取证、生成支持页到 PR、合并与 re-pin 的完整闭环（附 [support-template.md](skills/ecosystem-repo-change-workflow/references/support-template.md)、[fair-benchmarking.md](skills/ecosystem-repo-change-workflow/references/fair-benchmarking.md) 与 [pr-template.md](skills/ecosystem-repo-change-workflow/references/pr-template.md)）。

*注：本仓库面向 Jittor `2.0-refactor`，初始技能自历史提交 `151a1a7b4457757e5c078f636cb0d5630f39c7c3` 迁出，后续演进以 Git 历史为准。*
