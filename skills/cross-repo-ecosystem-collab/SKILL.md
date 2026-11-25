---
name: cross-repo-ecosystem-collab
description: 协调 Jittor 主仓、JittorEcosystem 下游仓与 jittor-dev-skills 三层仓库的并行开发、分流、Fork PR、compatibility.json pin 演进与多任务隔离。
---

# 主仓与 JittorEcosystem 多仓协同

当一个需求或缺陷横跨 `Jittor/jittor`（核心 / `compat/`）与 `JittorEcosystem/jittor-*`
（下游生态仓）时，按本 skill 组织跨仓分工、分支关系与 pin 演进，避免改动放错仓库、
污染上游主分支或留下失效证据。

## 1. 三层仓库职责与规则优先级

| 仓库层 | 唯一归属内容 | 禁止放入 | PR 路径 |
| --- | --- | --- | --- |
| `Jittor/jittor` | C++ 核心、JIT、多后端、`compat/` 公共 Torch 兼容 | 下游库专属 `adapters/`、过程看板、实验产物 | 个人 fork → PR 到 `2.0-refactor`（维护者合并） |
| `JittorEcosystem/jittor-*` | 库私有 adapter、`upstream/` 快照、官方测试与双语支持/验证页 | 通用张量数学实现、第二套框架身份 | 本仓 `task/<slug>` → PR 到 `main` |
| `JittorEcosystem/jittor-dev-skills` | 跨仓可复用操作技能与静态检查 | 特定项目规则、具体模型/硬件支持表、运行日志 | 本仓 `task/<slug>` → PR 到 `main` |

规则裁决顺序：**目标仓 `AGENTS.md` > 目标仓 `docs/` 与 `support/README.md` > 共享技能**。
每个仓的命令参数均以该仓源码内脚本 `--help` 为准。

## 2. 跨仓联动的标准工作流

1. **先分流再动手**：用 [downstream-library-adaptation](../downstream-library-adaptation/SKILL.md)
   的三行判据确认根因属于核心、`compat/` 还是下游 adapter。不要为了绕过主仓缺陷在下游打脆弱补丁。
2. **并行准备隔离环境**：按 [isolated-validation](../isolated-validation/SKILL.md) 在
   `$JITTOR_LAB_ROOT/worktrees/` 为每个涉及的仓库建独立 worktree，在
   `$JITTOR_LAB_ROOT/_state/<topic>/<run>/` 分配独立 `JITTOR_HOME` / `TMPDIR` / 日志目录。
   单测与 benchmark 不共享缓存。
3. **主仓改动先立最小闭环**：
   - 在个人 fork 基于最新 `origin/2.0-refactor` 建特性分支（不向 `Jittor/jittor` 直接 push）；
   - 写不依赖下游大模型的最小复现与回归测试，跑 `core` 层、目标设备测试、布局/清单与 `tests/structure`；
   - 按领域拆分为可独立编译、独立过 CI 的 PR 提给 `Jittor/jittor:2.0-refactor`。
4. **主仓 PR 合并前的下游联动（未合入期）**：
   - 可在下游仓基于主仓 fork 分支或集成分支做端到端复验，验证修复确实解决下游官方场景；
   - 若下游需先记录进度，对应支持页条目只能标为**部分验证（partial）**并显式写明依赖的主仓 PR 编号与缺口，
     不得标为已完整绑定上游的 `verified`。
5. **主仓合并后的下游 re-pin 闭环**：
   - 拿到上游合入后的框架完整提交 SHA `F`（以及配套 `compat_commit`，如适用）；
   - 在下游仓 `task/repin-<short-sha>` 分支更新 `compatibility.json`，**重跑所有受影响的分级证据**
     （host → 官方 L1 → L2 原生 PyTorch 对拍 → 性能），用 `support_matrix.py --update` 重新生成双语支持/验证页；
   - 单独提交 pin bump（或与对应证据更新成对），按 [ecosystem-repo-change-workflow](../ecosystem-repo-change-workflow/SKILL.md) 提 PR 到 `main`。

## 3. 多下游仓共性规范的演进

当一条协作或报告规则在多个 `JittorEcosystem/jittor-*` 仓重复出现时（例如 vLLM 风格的
Support/Validation 模板或公平性能对拍口径）：
- 将通用规范沉淀到 `jittor-dev-skills` 的 `references/`（如
  [support-template.md](../ecosystem-repo-change-workflow/references/support-template.md) 与
  [fair-benchmarking.md](../ecosystem-repo-change-workflow/references/fair-benchmarking.md)）；
- 各下游仓 `AGENTS.md` 只保留本仓特有约束（目录分组脚本名、展示设备列、特殊 guard 契约），
  不再在十余个仓复制粘贴大段相同文本。
