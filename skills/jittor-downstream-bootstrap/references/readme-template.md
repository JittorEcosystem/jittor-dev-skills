# 下游生态仓双语 README 模板（对齐 `jittor-vllm` 首页结构）

所有新建的 `JittorEcosystem/jittor-<slug>` 仓库统一交付配对的 `README.md`（中文默认）与 `README.en.md`（英文），
结构与 [jittor-vllm 首页](https://github.com/JittorEcosystem/jittor-vllm/blob/8b6b772f4cf6460b0724c0cc0268d677e89e3c6b/README.md) 保持一致：
1. 标题 + 语言切换与文档总入口；
2. 一句话说明用途与沿用的官方 API / CLI；
3. `版本与状态`（配套版本表 + 克制准确的已验证范围摘要，末尾链到 `docs/support*.md`）；
4. `开始使用`（固定三步：安装与启用 → 官方教程 → 测速）；
5. `文档`（固定 6 行任务导向导航表，中英文相对链接各自成对）；
6. `仓库结构`（7 个核心目录代码块 + 三仓边界声明 + 底部许可证与官方仓库链接）。

> 写作约束：
> - 「版本与状态」表中的上游版本、Jittor / `jittor-compat` 版本与提交、本 adapter 版本必须与 `compatibility.json`、`pyproject.toml` 完全一致；
> - 摘要只写**当前 pin 已实测通过**的测试数、场景与硬件平台，未测设备/模型/训练/性能一律写明「需分别验收」或「未验证」，不得提前写夸大声明；
> - 中文页相对链接指向 `docs/<page>.md`，英文页相对链接指向 `docs/<page>.en.md`，修改一侧时同步另一侧。

---

## `README.md` 模板（中文）

```markdown
# Jittor <DisplayName>

[English](README.en.md) · [使用文档](docs/index.md)

让固定版本的 **<DisplayName>** 通过 **Jittor + jittor-compat** 运行。安装并启用 Jittor 前端后，继续使用官方 Python API（如 `<PrimaryAPI>`）与 `<PrimaryCLI>`。

## 版本与状态

| 组件 | 配套版本 |
|---|---|
| <DisplayName> | <upstream-version> |
| Jittor / jittor-compat | <jittor-version>（`<framework-short-sha>`） |
| 本 adapter | 2.0.0.dev1（开发版） |

当前验证覆盖 **<N> 项 host 契约测试**与 **<M> 项官方测试/代表场景**（详见实际执行记录）。实测平台为 `<OS/Arch>` 与 `<Tested Hardware>`；其他芯片、未列出场景及生产性能需分别验收。详见[功能与芯片支持](docs/support.md)。

## 开始使用

1. 按[安装与运行](docs/quickstart.md)安装配套依赖并启用 Jittor 前端。核心修复随依赖安装，无需手动补丁。
2. 使用[固定版本的官方教程](docs/upstream-guide.md)，保持官方 API 与命令入口。
3. 部署后按[测速指南](docs/benchmarks.md)测量常用任务。

## 文档

| 我要做什么 | 入口 |
|---|---|
| 安装并尝试运行 | [安装与运行](docs/quickstart.md) |
| 查询某功能、某芯片是否支持 | [功能与芯片支持](docs/support.md) |
| 运行测试、查看当前验收 | [测试与验证](docs/testing.md) |
| 查看已选配置与验证证据 | [验证记录](docs/validation.md) |
| 比较延迟与吞吐 | [测速](docs/benchmarks.md) |
| 升级适配或创建其他库的 adapter | [开发与维护](docs/development.md) |

## 仓库结构

    jittor_<slug>/       <DisplayName> 专属适配与版本守卫代码
    upstream/            固定版本的官方测试、示例与来源校验
    tests/               adapter 自身测试
    examples/            最小接入示例
    support/             支持声明、当前测试证据及场景模板
    tools/               测试、测速和维护工具
    docs/                面向使用者与维护者的中英文文档

每个下游项目独立维护一个仓库；通用计算能力修回 Jittor，Torch 公共语义修回 compat。本仓的目录职责与维护方式可作为其他 adapter 的参考，支持声明必须由各项目自己的测试产生。

[许可证](LICENSE.txt) · [官方 <DisplayName>](<upstream-repo-url>)
```

---

## `README.en.md` 模板（English）

```markdown
# Jittor <DisplayName>

[中文](README.md) · [Documentation](docs/index.en.md)

Run a pinned **<DisplayName>** release through **Jittor + jittor-compat**. After installing and activating the Jittor frontend, continue using official Python APIs (such as `<PrimaryAPI>`) and `<PrimaryCLI>`.

## Versions and status

| Component | Compatible version |
|---|---|
| <DisplayName> | <upstream-version> |
| Jittor / jittor-compat | <jittor-version> (`<framework-short-sha>`) |
| Adapter | 2.0.0.dev1 (development release) |

Current validation covers **<N> host contract tests** and **<M> official tests/representative scenarios** (see recorded evidence). Tested platforms are `<OS/Arch>` and `<Tested Hardware>`. Other chips, unlisted scenarios, and production performance require separate acceptance. See [feature and hardware support](docs/support.en.md).

## Getting started

1. Follow [installation and usage](docs/quickstart.en.md) to install dependencies and activate the frontend. Core fixes arrive through dependencies without manual patches.
2. Follow the [pinned official tutorials](docs/upstream-guide.en.md), retaining upstream APIs and commands.
3. Measure common workloads with the [benchmark guide](docs/benchmarks.en.md).

## Documentation

| Task | Guide |
|---|---|
| Install and try the adapter | [Installation and usage](docs/quickstart.en.md) |
| Check a feature or chip | [Feature and hardware support](docs/support.en.md) |
| Run tests and inspect current acceptance | [Testing](docs/testing.en.md) |
| Inspect selected configurations and evidence | [Validation records](docs/validation.en.md) |
| Compare latency and throughput | [Benchmarks](docs/benchmarks.en.md) |
| Maintain this adapter or start another | [Development](docs/development.en.md) |

## Repository layout

    jittor_<slug>/       <DisplayName>-specific integration and version guards
    upstream/            Pinned official tests, examples and source checks
    tests/               Adapter-owned tests
    examples/            Minimal integration examples
    support/             Support claims, current evidence and scenario template
    tools/               Test, benchmark and maintenance tools
    docs/                Bilingual user and maintainer documentation

Maintain one repository per downstream project. General computation belongs in Jittor; public Torch semantics belong in compat. Other adapters can reuse this layout and maintenance approach, but must earn their own support claims through testing.

[License](LICENSE.txt) · [Official <DisplayName>](<upstream-repo-url>)
```
