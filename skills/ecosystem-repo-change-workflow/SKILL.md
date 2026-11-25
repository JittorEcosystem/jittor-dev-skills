---
name: ecosystem-repo-change-workflow
description: 在 JittorEcosystem 下游仓库完成一次可验收改动并按正确流程提交：隔离环境、分级验证、支持证据生成、PR、合并与 re-pin。
---

# 生态库改动与提交

本 skill 描述下游生态仓库一次改动的完整交付闭环。问题归属（核心、`compat/` 还是下游仓）先按
[downstream-library-adaptation](../downstream-library-adaptation/SKILL.md) 的三行判据分流；
跨主仓与下游仓的多仓联动节奏见 [cross-repo-ecosystem-collab](../cross-repo-ecosystem-collab/SKILL.md)。

目标项目自己的 `AGENTS.md`、`CONTRIBUTING.md` 和 `support/README.md` 优先于本 skill；
命令参数以各仓 `tools/` 下脚本的 `--help` 为准。

## 1. 仓库与分支边界

| 仓库 | 开发位置 | 集成方式 | 合并 |
| --- | --- | --- | --- |
| `Jittor/jittor` | 个人 fork 建分支 | PR 到上游 `2.0-refactor`（不可直接 push 上游） | 只提 PR，由维护者合并 |
| `JittorEcosystem/jittor-*` | 本仓 `task/<slug>` | PR 到 `main` | 必需检查与证据通过后合并 |
| `JittorEcosystem/jittor-dev-skills` | 本仓 `task/<slug>` | PR 到 `main` | 检查通过后合并 |

- 一任务一 worktree、一独立 `JITTOR_HOME`/`cache_name`（见 [isolated-validation](../isolated-validation/SKILL.md)）。
- 下游仓库通过 `compatibility.json` 固定上游版本与框架/compat 提交 SHA；换 pin 后必须重跑受影响证据。

## 2. 开工与改动硬约束

1. 读目标仓 `AGENTS.md`、`support/README.md` 与 `compatibility.json`。
2. 同步远端并记录基线 SHA（有未提交改动先记 `git diff | sha256sum`，不覆盖远端更新）：
   ```bash
   git fetch origin
   git switch -c task/<slug> origin/main
   git rev-parse HEAD
   git status --short
   ```
3. 先最小复现再修改：记录命令、上游版本、框架 pin、设备、输入、期望与实际结果。
4. 改动硬约束：
   - 一个 PR 只处理一组相关改动；pin bump 与功能改动尽量分提交；
   - 保留上游源码与版本 guard，并带回滚/归属负向测试；`upstream/` 快照字节与许可证保持原样；
   - 双语文档成对维护（`X.md` / `X.en.md`）；生成的 `docs/support*.md` 与 `docs/validation*.md` 禁止手改；
   - 不使用宽泛 `except` 隐藏错误；只显式暂存任务文件，不使用 `git add -A`。

## 3. 分级验证阶梯

按改动影响逐级取证，高一级结论不能由低一级推导：

| 等级 | 回答的问题 | 典型入口（下游仓） | 不能证明什么 |
| --- | --- | --- | --- |
| host / package | 集成包能安装、导入、通过契约/打包测试 | `tools/run_host_tests.py`、`tools/check_package.py` | 数值、训练、真实设备 |
| 官方 L1 | 官方测试/示例在声明设备上实际跑通 | `tools/run_upstream_tests.py` 或该仓 gate 脚本 | 跨框架数值一致 |
| L2 数值 | 与独立原生 PyTorch（无 shim）的前向/梯度一致 | `tools/l2_parity.py compare` | 性能、整库覆盖 |
| 可训练 | 多步 loss、梯度与参数轨迹一致，冻结参数不变 | 多步训练脚本 | 未执行的模型或 dtype |
| 真实设备 | 目标芯片真实执行且零静默 fallback | 设备探针 + 真实 workload | 其他芯片 |
| 性能 | 同口径下优于或持平基线 | 见 [公平性能对拍口径](references/fair-benchmarking.md) | 正确性 |

## 4. 证据记录与支持页生成

下游仓库的证据格式、任务排序、展示/证据设备分离、状态语义与 `support_matrix.py` 校验规则，
统一遵循 [Support / Validation 模板与证据契约](references/support-template.md)。

## 5. 提交、PR 与合并

提交前确认 `git status --short`、`git diff --stat`、`git diff --check` 干净，且无 token、日志、
缓存、模型或个人绝对路径。提交信息用简明英文（`<type>: <imperative summary>`），正文写问题、根因、
改动与验证；PR 描述使用 [PR 描述模板](references/pr-template.md)。

- **仅改下游适配层**：`task/<slug>` → 补归属/回滚负向测试与分级证据 → `support_matrix.py --update` →
  `git push -u origin task/<slug>` → 开 PR 到 `main` → CI 与证据全过按仓库惯例合并并清理分支。
- **涉及主仓修复 + 下游 re-pin**：先在主仓 fork 开 PR 到 `2.0-refactor`（只提 PR 不自行合并）；
  主仓合入拿到框架 SHA 后，再更新下游 `compatibility.json`、重跑受影响证据并提下游 re-pin PR
  （详细跨仓协调见 [cross-repo-ecosystem-collab](../cross-repo-ecosystem-collab/SKILL.md)）。
- **评审与回退**：修 CI 用新提交，不靠禁用/跳过检查过关；已合并问题用 revert PR 回退，不改写共享历史；
  上游回退或 pin 失效时，下游回到可用旧提交并重跑证据。

## 6. 完成定义

- [ ] 有最小复现、正确分层归属及回归测试（含负向 guard）。
- [ ] 声明设备上的官方场景、数值（如适用）与性能（如适用）均已绑定当前 `compatibility.json` pin。
- [ ] 双语支持/验证页由 `support_matrix.py --update` 重新生成，无手改状态。
- [ ] PR 描述含可复现命令、环境、skip/限制与回滚方式；主仓 PR 仅走 fork 且未自行合并。
- [ ] 无凭据/私有路径/仓内产物；任务完成后清理临时进程与分支。
