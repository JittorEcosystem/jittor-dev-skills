---
name: jittor-ecosystem-workflow
description: 协调 Jittor 主仓与 JittorEcosystem 下游生态仓的跨仓问题分流、Fork PR、下游改动取证、双语支持页生成与 compatibility.json re-pin 闭环。用于所有下游库适配、主仓/下游联动修复与生态 PR；新建全新生态仓见 jittor-downstream-bootstrap。
---

# 主仓与 JittorEcosystem 协同开发与下游改动工作流

## 何时使用 / 何时不用
- **使用**：已有生态仓的下游库报错分流（核心 / `compat/` / 下游仓）、在 `JittorEcosystem/jittor-*` 改代码/取证/更新 `support_matrix` 并提 PR、跨主仓 Fork PR 与下游 `compatibility.json` re-pin 联动。
- **不用**：来了一个全新的第三方库、需要新建或初始化 `JittorEcosystem/jittor-<slug>` 仓（先执行 [jittor-downstream-bootstrap](../jittor-downstream-bootstrap/SKILL.md) 完成建仓、打包契约、版本锁与首版骨架，涉及主仓缺口时再回到本技能走 Fork PR 与 re-pin 闭环）；纯主仓内部算法优化（优先主仓对应技能）。

**规则优先级**：目标仓 `AGENTS.md` > 目标仓 `docs/` 与 `support/README.md` > 本技能。工具参数以各仓脚本 `--help` 为准。

### 何时需要新建 `jittor-<slug>` 仓（入口判据）
- 主仓不保留 `adapters/`，也不在主仓维护逐库版本锁与支持矩阵。只要新下游库需要对外提供**固定版本锁、官方测试快照、双语支持/验证矩阵、独立 `pip` 集成包或私有 adapter 入口**，无论首版是否需要私有 patch，都应按 [jittor-downstream-bootstrap](../jittor-downstream-bootstrap/SKILL.md) 新建 `JittorEcosystem/jittor-<slug>`。
- 若只是在主仓做一次性的通用 `compat/` 算子对齐且不纳入生态独立发布，直接在主仓补通用回归测试即可，不新建生态仓。

## 1. 三仓边界与问题分流（三行判据）

| 问题归属 | 修改位置 | 分支与合并规则 | 必须带的证据 |
| --- | --- | --- | --- |
| 缺少计算能力、数值/梯度错误、图/运行时缺陷 | 主仓 `Jittor/jittor`（`src/`、`python/`、`backends/`） | 个人 fork → PR 到 `2.0-refactor`（**禁止直接 push/merge 上游**） | 不依赖下游大模型的最小算子/梯度/运行时测试 |
| 公共 Torch 签名、对象身份或共享语义不兼容 | 主仓 `Jittor/jittor` 的 `compat/` | 同上 | 公共 Torch API 行为与结构回归 |
| 下游私有 API、插件注册、入口或版本差异 | `JittorEcosystem/jittor-*` | 本仓 `task/<slug>` → PR 到 `main` | host/package + 官方 L1 + 适用 L2/设备证据 |

- 绝不为通过某个库在下游复制第二套数学实现、伪造版本、改写全局框架身份或宽泛捕获异常（详见主仓[兼容原则](https://github.com/Jittor/jittor/blob/2.0-refactor/docs/development/compatibility/principles.md)与[下游验证协议](https://github.com/Jittor/jittor/blob/2.0-refactor/docs/development/testing/downstream-scorecards.md)）。
- 主仓 `tools/ecosystem/` 仅保留仍被主仓门禁调用的脚本，其存在不代表对应库已验收。

## 2. 分级取证阶梯（高一级不可由低一级推导）

| 等级 | 回答的问题 | 典型入口（下游仓） | 不能证明什么 |
| --- | --- | --- | --- |
| host / package | 安装、导入、版本 guard、回滚与打包契约通过 | `tools/run_host_tests.py`、`tools/check_package.py` | 数值、训练、真实设备 |
| 官方 L1 | 固定版本官方测试/示例在声明设备实际跑通 | `tools/run_upstream_tests.py` 或该仓 gate 脚本 | 跨框架数值一致 |
| L2 数值 | 与**独立原生 PyTorch（无 shim）**同版本/权重/输入对拍前向与梯度 | `tools/l2_parity.py compare` | 性能、整库覆盖 |
| 可训练 | 多步 loss、梯度与参数轨迹一致，冻结参数不变 | 多步训练脚本 | 未执行模型或 dtype |
| 真实设备 | 目标芯片实际执行且零静默 fallback | 设备探针 + 实际 workload | 其他芯片 |
| 性能 | 同口径三组对照快于或持平基线 | 见 [fair-benchmarking.md](../jittor-performance-engineering/references/fair-benchmarking.md) | 正确性 |

## 3. 跨仓联动与 Re-pin 闭环

1. **同步与隔离**：按 [jittor-env-and-gates](../jittor-env-and-gates/SKILL.md) 在 `$JITTOR_LAB_ROOT/worktrees/` 为涉及仓库建独立 worktree 与缓存，记录各仓完整基线 SHA。
2. **仅改下游适配层**：`task/<slug>` 最小复现 → 改适配并补归属/回滚负向测试（`upstream/` 原件字节与许可证不动）→ 分级取证 → `python tools/support_matrix.py --update` 生成双语页（禁手改）→ 显式暂存提交并提 PR 到 `main`。
3. **涉及主仓修复 + 下游 re-pin**：
   - 先在主仓 fork 开独立 PR 到 `Jittor/jittor:2.0-refactor`；
   - 主仓合入前如需在下游临时复验，支持页只能标为**部分验证（partial）**并写明依赖的主仓 PR 编号；
   - 主仓合入拿到框架 SHA `F` 后，在下游更新 `compatibility.json`（pin bump 与功能改动尽量分提交），**重跑所有受影响证据**并运行 `support_matrix.py --update`，再合入下游 PR。
4. **回退与安全**：已合并问题用 revert PR 回退；换 pin 或上游回退时下游同步回到可用旧提交并重跑证据。GitHub 走 SSH remote，绝不提交 token、日志、缓存、模型或个人绝对路径。

## 4. 延伸参考（按需读取）
- 跨 13 个生态仓统一的 Support / Validation 模板与状态契约：[support-template.md](references/support-template.md)
- 标准 PR 描述与验收清单模板：[pr-template.md](references/pr-template.md)
- 跨框架公平性能对拍口径：[fair-benchmarking.md](../jittor-performance-engineering/references/fair-benchmarking.md)
