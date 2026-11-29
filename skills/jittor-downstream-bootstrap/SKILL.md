---
name: jittor-downstream-bootstrap
description: 在 JittorEcosystem 为新下游库新建或初始化独立的 jittor-<slug> 仓库，覆盖建仓决策、命名与许可核验、端到端初始化步骤、pyproject/entry-point/compatibility.json 契约、官方测试快照、CI 门禁、双语支持页与首版验收。用于从零建仓或补齐早期仓缺项；已有仓日常改动与 re-pin 见 jittor-ecosystem-workflow。
---

# 新建 JittorEcosystem 下游仓库（`jittor-<slug>`）

## 何时使用 / 何时不用
- **使用**：来了一个新的下游 Torch 生态库，需要在 `JittorEcosystem` 下新建 `jittor-<slug>` 仓库；或补齐早期仓库缺失的目录骨架、打包/插件入口、版本锁与支持页生成流程。
- **不用**：已有仓库的日常缺陷修复、适配改动与 re-pin（用 [jittor-ecosystem-workflow](../jittor-ecosystem-workflow/SKILL.md)）。

## 1. 建仓原则与仓库形态

- **统一采用标准集成包形态**：新仓默认包含可安装的 `jittor_<slug>/` 包、`pyproject.toml`、`MANIFEST.in`、`compatibility.json`、`upstream/`、`support/`、`tools/`、`tests/`、`docs/` 与 `.github/workflows/ci.yml`。即使所选官方场景目前只需主仓 `jittor-compat`、无需私有 patch，仍保留最小包壳（含版本守卫、版本锁、官方快照与双语支持/验证页），避免后续补齐时出现结构分叉。
- **三行判据前置**：通用计算缺陷去主仓 `Jittor/jittor`，公共 Torch 语义去主仓 `compat/`，本仓只放该库私有的探测/插件注册/版本差异适配（详见 [jittor-ecosystem-workflow](../jittor-ecosystem-workflow/SKILL.md)）。

## 2. 端到端建仓流程（6 步闭环）

1. **查重、命名与许可核验**
   - 核对 [JittorEcosystem](https://github.com/orgs/JittorEcosystem/repositories) 是否已有对应仓库。
   - 命名规范：每库一个全小写连字符仓库与发行包名 `jittor-<slug>`（对齐上游 PyPI/项目名），Python import 名用下划线 `jittor_<slug>`，默认分支统一为 `main`。
   - 核对上游开源许可证（确认 `upstream/` 收录官方测试/配置允许再分发，并完整保留上游原始许可证声明）；在 GitHub 组织下新建仓库与首次推送按用户授权执行，走 SSH remote。
2. **选定上游基线与原生 PyTorch 参考**
   - 选定一个明确的稳定上游 release 及对应完整源码 commit SHA（禁止飘浮 `main`/无版本上限依赖）。
   - 先在独立的原生 PyTorch 环境（不启用 shim）确认所选核心官方测试与代表场景能正常跑通，作为后续 L1/L2 验收基线。
3. **初始化目录骨架、首页文档、版本锁与集成包契约**
   - 在 `$JITTOR_LAB_ROOT/<slug>/`（或独立本地目录，绝不放在主仓内）按 [repository-layout.md](references/repository-layout.md) 初始化骨架与模板文件，并按 [readme-template.md](references/readme-template.md) 生成对齐 `jittor-vllm` 风格的双语 `README.md` / `README.en.md`（标题与语言切换 → 一句话用途与官方入口 → 版本与状态 → 三步上手 → 6 行文档导航表 → 7 目录结构与边界声明 → 许可证与官方链接）。
   - `compatibility.json`、`pyproject.toml`、运行时版本 guard 与双语 `README` 四处版本锁保持完全一致：主仓依赖精确指向 `https://codeload.github.com/Jittor/jittor/tar.gz/<full-sha>` 与 `#subdirectory=compat`，上游依赖精确固定为 `<pkg>==<ver>`。
   - `pyproject.toml` 声明 `[project.entry-points."jittor.module_patches"]`（`jittor_<slug> = "jittor_<slug>:register"`），并设 `include-package-data = false`；`MANIFEST.in` 将审计与文档文件纳入 sdist。
   - `jittor_<slug>/__init__.py` 严格满足 **import 无副作用**（仅导出 `register`，导入本身不激活任何 patch）；适配器通过 `jittor.compat.module_patcher.patch_method(..., expected=...)`、`@required_patch` 与 `require_version(...)` 实现显式版本拒绝与可回滚修改。
4. **上游功能发现、快照锁定与支持页初始化**
   - 从固定上游提交梳理官方单测、可运行示例与注册表，按语义场景合并模型/设备变体，记录来源与适用条件。
   - 在许可范围内将选中的官方测试、fixtures 与配置纳入 `upstream/` 快照（保持原字节与许可证不变），用 `tools/upstream_inventory.py` 维护 `upstream/lock.json` 逐文件 SHA-256。
   - 编写 `support/scope.json` 与 `support/tasks.json`（首行固定 `unit-tests`，按人工优先级排序，遵循 [support-template.md](../jittor-ecosystem-workflow/references/support-template.md)），执行 `python tools/support_matrix.py --update` 生成初始双语 `docs/support*.md` 与 `docs/validation*.md`（未测设备一律保持 `unverified`）。
5. **首版验收与跨仓缺口闭环**
   - 在干净环境跑通全部基础门禁：`upstream_inventory.py`（来源锁）、`support_matrix.py`（生成页一致）、`run_host_tests.py`（含导入无副作用、版本拒绝、注册归属与回滚负向测试）、`python -m build` + `check_package.py`（校验 wheel 仅含 `jittor_<slug>/*.py`，sdist 包含完整审计目录）。
   - 在声明的目标设备上实际执行至少一个官方场景并导入绑定当前 pin 的证据；若发现主仓核心或 `compat/` 缺口，按 [jittor-ecosystem-workflow](../jittor-ecosystem-workflow/SKILL.md) 在主仓 fork 提 PR（主仓合入前支持页只能标 `partial` 并附 PR 链接；合入后更新 `compatibility.json` / `pyproject.toml` pin 并重跑受影响证据）。
   - 暂缺目标硬件标 `unverified`，外部前置障碍标 `blocked`；绝不以 host 测试或导入成功冒充数值或设备支持。
6. **推送首版、校验 CI 并转入日常维护**
   - 核查无凭据、原始日志、模型权重、编译缓存或个人绝对路径后显式暂存提交，推送到 `JittorEcosystem/jittor-<slug>`（`main` 或首版 PR），确认 `.github/workflows/ci.yml` 全绿。
   - 后续迭代、增补任务、主仓协同与 re-pin 统一转入 [jittor-ecosystem-workflow](../jittor-ecosystem-workflow/SKILL.md)。

## 3. 延伸参考
- 完整仓库骨架、标准 `pyproject.toml` / `MANIFEST.in` / `compatibility.json` / CI 模板、最小 `tools/` 清单与参考检查命令：[repository-layout.md](references/repository-layout.md)
- 对齐 `jittor-vllm` 结构的双语 `README.md` / `README.en.md` 首页模板：[readme-template.md](references/readme-template.md)
- 统一的支持/验证页状态与排序规范：[support-template.md](../jittor-ecosystem-workflow/references/support-template.md)
