---
name: jittor-downstream-bootstrap
description: 在 JittorEcosystem 为固定版本的下游库新建或初始化独立仓库，确定目录骨架、版本锁、官方测试快照、双语支持/验证表与首版验收。仅用于新库建仓或补齐缺项；日常改动见 jittor-ecosystem-workflow。
---

# 新建 JittorEcosystem 下游仓库

## 何时使用 / 何时不用
- **使用**：为新的下游库创建 `JittorEcosystem/jittor-<slug>` 仓库，或补齐早期仓库缺失的目录骨架、版本锁与支持页生成流程。
- **不用**：已有仓库的日常缺陷修复、适配改动与 re-pin（用 [jittor-ecosystem-workflow](../jittor-ecosystem-workflow/SKILL.md)）。

## 1. 仓库命名与版本锁

1. 核对 [JittorEcosystem](https://github.com/orgs/JittorEcosystem/repositories) 是否已有对应仓库；每库一个 `jittor-<slug>`，Python 包名用连字符，import 名用下划线，沿用默认 `main` 分支（新建与推送按用户授权执行）。
2. 在 `compatibility.json` 固定上游 release、完整源码 SHA、实际安装依赖以及 Jittor core / `jittor-compat` 版本与完整提交，确保安装元数据、上游锁、运行时版本 guard 与 README 一致。
3. 按 [jittor-ecosystem-workflow](../jittor-ecosystem-workflow/SKILL.md) 三行判据确定实现位置；即使所选场景仅需 `compat/`，仓库仍负责版本锁、测试与证据。

## 2. 上游功能发现与快照

1. 从固定上游提交梳理官方测试、可运行示例与注册表，按语义场景合并变体，记录出处与适用条件。
2. 在许可证允许范围内将选中的原始官方测试、fixtures 与配置纳入 `upstream/` 快照，保留原字节与许可证并做逐文件 SHA-256 校验；独立维护本仓 adapter 回归测试。
3. 维护双语功能与芯片支持表，结构、排序、展示/证据设备分离与状态定义统一遵循 [support-template.md](../jittor-ecosystem-workflow/references/support-template.md)。

## 3. 首版验收底线

- 按 [repository-layout.md](references/repository-layout.md) 交付骨架，在干净环境验证安装、host 契约、打包（wheel/sdist）、来源锁与生成页一致性。
- 在声明的目标设备上实际运行至少一个官方场景并留存绑定当前 pin 的证据；暂缺设备标 `unverified`，有外部障碍标 `blocked`，绝不以 host 测试或导入成功冒充设备支持。
- 首版提交与后续维护按 [jittor-ecosystem-workflow](../jittor-ecosystem-workflow/SKILL.md) 执行。

## 4. 延伸参考
- 完整仓库骨架、任务落地方案与参考检查命令：[repository-layout.md](references/repository-layout.md)
