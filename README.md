# Jittor Development Skills

Jittor 主仓（`Jittor/jittor`）与生态组织（`JittorEcosystem`）共享的可复用工程技能库（**v2 架构：13 个正交领域 Skill + 按需深读 `references/`**）。

本仓库遵循 **Progressive Disclosure（渐进式披露）** 设计：每个顶层技能对应一个高内聚、正交的工程任务域，
`SKILL.md` 聚焦触发边界与核心闭环，细分专题核查表、模板与协议沉淀在各自 `references/` 下按需读取；
各项目自己的 `AGENTS.md` 维护该仓库规则，且**目标项目 `AGENTS.md` 优先于共享技能**。

## 克隆与一键安装到 Agent

```bash
export JITTOR_LAB_ROOT="${JITTOR_LAB_ROOT:-$(cd .. && pwd)/jittor-lab}"
mkdir -p "$JITTOR_LAB_ROOT"
git clone git@github.com:JittorEcosystem/jittor-dev-skills.git "$JITTOR_LAB_ROOT/jittor-dev-skills"

# 按仓库场景一键软链安装到 Cursor / Codex / Claude（profile: core | ecosystem | ascend | all）
python3 "$JITTOR_LAB_ROOT/jittor-dev-skills/tools/install_skills.py" --target cursor --profile core
python3 "$JITTOR_LAB_ROOT/jittor-dev-skills/tools/install_skills.py" --target codex --profile ecosystem
```

使用前先读目标项目的 `AGENTS.md` 与开发入口（主仓见[整体架构与运行原理](https://github.com/Jittor/jittor/blob/2.0-refactor/docs/development/architecture-overview.md)与
[开发文档索引](https://github.com/Jittor/jittor/blob/2.0-refactor/docs/development/index.md)）。
技能中的相对命令从**相应的 Jittor 主仓或下游仓库根目录**执行；工具随各自源码维护，技能存在不代表某项硬件或下游库已验收。

## 三仓协同职责一览

| 仓库层 | 负责内容 | PR 方向 |
| --- | --- | --- |
| `Jittor/jittor` | 核心计算、延迟图、分层 JIT/NVRTC、多后端及通用 `compat/` 语义 | 个人 fork → `Jittor/jittor:2.0-refactor`（由维护者合并） |
| `JittorEcosystem/jittor-*` | 逐库私有 adapter、`upstream/` 版本快照、官方测试与双语支持/验证页 | 本仓 `task/<slug>` → `main`（换 pin 必重跑证据） |
| `JittorEcosystem/jittor-dev-skills` | 跨仓可复用技能、通用模板、机读清单与静态检查 | 本仓 `task/<slug>` → `main`（`check_skills.py` + `unittest`） |

## 按任务快速路由（13 个核心技能）

| # | 技能 | Profiles | 负责场景与下沉专题（`references/`） |
| --- | --- | --- | --- |
| 1 | [jittor-env-and-gates](skills/jittor-env-and-gates/SKILL.md) | `all`, `core`, `ecosystem`, `ascend` | 隔离 worktree/缓存、源码/wheel 来源核验；延伸：[门禁执行核验](skills/jittor-env-and-gates/references/gate-verification.md)、[门禁分层预算](skills/jittor-env-and-gates/references/gate-tier-budget.md) |
| 2 | [jittor-ecosystem-workflow](skills/jittor-ecosystem-workflow/SKILL.md) | `all`, `core`, `ecosystem` | 核心/`compat/`/生态仓三行分流、Fork PR 与 `compatibility.json` re-pin、下游改动取证；延伸：[支持页模板](skills/jittor-ecosystem-workflow/references/support-template.md)、[PR 模板](skills/jittor-ecosystem-workflow/references/pr-template.md) |
| 3 | [jittor-downstream-bootstrap](skills/jittor-downstream-bootstrap/SKILL.md) | `all`, `core`, `ecosystem` | 为新下游库新建 `JittorEcosystem/jittor-<slug>` 仓：端到端建仓流程、打包/插件契约、版本锁与首版验收；延伸：[仓库骨架与模板](skills/jittor-downstream-bootstrap/references/repository-layout.md)、[双语 README 模板（对齐 jittor-vllm）](skills/jittor-downstream-bootstrap/references/readme-template.md) |
| 4 | [jittor-core-and-build](skills/jittor-core-and-build/SKILL.md) | `all`, `core` | 核心 C++ 重编、配置指纹与导入耗时；延伸：[Tier-0 与 NVRTC](skills/jittor-core-and-build/references/tiered-jit-nvrtc.md)、[CPU PCH 与 CAS 缓存](skills/jittor-core-and-build/references/shared-cache-pch.md)、[PyJT 绑定](skills/jittor-core-and-build/references/pyjt-bindings.md)、[编译失败归属](skills/jittor-core-and-build/references/compile-failure-attribution.md) |
| 5 | [jittor-graph-and-memory](skills/jittor-graph-and-memory/SKILL.md) | `all`, `core` | 图连接、存活性、`NodePool` 与 `StorageVersion` 属性测试；延伸：[Allocator 开关矩阵](skills/jittor-graph-and-memory/references/allocator-flag-matrix.md)、[GIL 挂死定位](skills/jittor-graph-and-memory/references/gil-and-hangs.md)、[进程全局状态](skills/jittor-graph-and-memory/references/process-global-state.md) |
| 6 | [jittor-cuda-graph-and-async](skills/jittor-cuda-graph-and-async/SKILL.md) | `all`, `core` | `graph_replay` / `capture_step` / `jt.graphed_module` 与 `async_execution` 跨线程流交接验坑 |
| 7 | [jittor-external-kernels](skills/jittor-external-kernels/SKILL.md) | `all`, `core` | Triton（`CudaLaunchOp`）、TileLang（`TvmFfiLaunchOp` / TVM-FFI C ABI）与 `ExternalKernelOp` 原生集成验收 |
| 8 | [jittor-parity-and-semantics](skills/jittor-parity-and-semantics/SKILL.md) | `all`, `core`, `ecosystem` | 独立前向/反向数值参考、输入污染与梯度静默；延伸：[优化器逐步对拍](skills/jittor-parity-and-semantics/references/optimizer-diffing.md)、[Checkpoint Stride 验证](skills/jittor-parity-and-semantics/references/checkpoint-stride-oracle.md) |
| 9 | [jittor-torch-compat](skills/jittor-torch-compat/SKILL.md) | `all`, `core`, `ecosystem` | `compat/` 一族 Torch API 归属提升、installer 闭包审计与静默空操作（noop）排查 |
| 10 | [jittor-performance-engineering](skills/jittor-performance-engineering/SKILL.md) | `all`, `core`, `ecosystem`, `ascend` | 构图/规划/执行诊断与 ACL 探针；延伸：[公平跨框架对拍](skills/jittor-performance-engineering/references/fair-benchmarking.md)、[Codegen/库选择/归约证明](skills/jittor-performance-engineering/references/cuda-kernel-proofs.md)、[Roofline 与单核冷编译](skills/jittor-performance-engineering/references/roofline-and-cold-profile.md) |
| 11 | [jittor-device-and-distributed](skills/jittor-device-and-distributed/SKILL.md) | `all`, `core` | MPI/NCCL 集合通信、rendezvous 与分布式生命周期；延伸：[Native FSDP 协议](skills/jittor-device-and-distributed/references/native-fsdp.md)、[多卡归属与 CUDA 负向路径](skills/jittor-device-and-distributed/references/multi-device-and-negative-paths.md) |
| 12 | [jittor-ascend-acl](skills/jittor-ascend-acl/SKILL.md) | `all`, `ascend` | 无 CANN 桩语法/ABI 检查与 ACL 包装静态等价；延伸：[真实多卡 HCCL 验收](skills/jittor-ascend-acl/references/hccl-on-device.md) |
| 13 | [jittor-refactor-governance](skills/jittor-refactor-governance/SKILL.md) | `all`, `core` | 同族缺陷固化为 `tests/structure/` 结构规则与纯代码搬移/大文件拆分等价验证 |

机读清单与旧技能名映射表位于 [`skills/manifest.json`](skills/manifest.json)。校验命令：

```bash
python3 tools/check_skills.py
python3 -m unittest discover -s tests -v
```

*注：本仓库面向 Jittor `2.0-refactor`，初始技能自历史提交 `151a1a7b4457757e5c078f636cb0d5630f39c7c3` 迁出，v2 将 35 项细碎笔记收敛为 13 个正交核心技能与结构化 `references/`。*
