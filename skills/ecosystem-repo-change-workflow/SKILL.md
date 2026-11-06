---
name: ecosystem-repo-change-workflow
description: 在 JittorEcosystem 下游仓库完成一次可验收改动并按正确流程提交：归属判断、隔离环境、分级验证、支持证据、PR、合并与 re-pin。
---

# 生态库改动与提交

本 skill 描述一次改动的完整闭环：从同步基线、定位修改层、验证取证，到提交 PR、合并和
更新下游固定提交。问题应该改在主仓核心、`compat/` 还是下游仓库，先按
[downstream-library-adaptation](../downstream-library-adaptation/SKILL.md) 的三行判据分流；
本 skill 不重复那套判据。

目标项目自己的 `AGENTS.md`、`CONTRIBUTING.md` 和 `support/README.md` 优先于本 skill。
命令参数以各仓 `tools/` 下脚本的 `--help` 为准；下面是流程与证据要求，不是一套复制到
所有仓库的固定命令。

## 仓库与分支边界

| 仓库 | 开发位置 | 集成方式 | 合并 |
| --- | --- | --- | --- |
| `Jittor/jittor` | 自己的 fork 中建 task 分支 | PR 到上游 `2.0-refactor`，或先 PR 到 fork 集成分支再统一提 PR | 只提 PR，不合并；由维护者处理 |
| `JittorEcosystem/jittor-*` | 本仓 `task/<slug>` 分支 | PR 到 `main` | 必需检查与证据通过后可合并 |
| `JittorEcosystem/jittor-dev-skills` | 本仓 `task/<slug>` 分支 | PR 到 `main` | 同上 |

- 不要向 `Jittor/jittor` push 任务分支。所有开发分支放在 fork；需要上游评审时从 fork
  开 PR。集成分支到上游的 PR 保持 open，不自行合并。
- 一个任务一个 worktree、一个 `JITTOR_HOME`/`cache_name`。不要和他人共用 checkout、
  编译缓存或测试缓存；不要删除或复用别人正在使用的缓存目录。
- 下游仓库通过 `compatibility.json` 固定框架源码与 compat 提交。任何证据都只对它所绑定
  的提交有效；换 pin 后必须重跑受影响证据。
- 主仓 PR 的 base 是 `2.0-refactor`（或当前维护分支）；不要向 `master`/`main` 开功能 PR。

## 开工

1. 读目标仓库的 `AGENTS.md`、`support/README.md`、相关 `docs/` 页面和工具 `--help`。
2. 同步远端并记录基线：

   ```bash
   git fetch origin
   git switch -c task/<slug> origin/main
   git rev-parse HEAD
   git status --short
   ```

   主仓在 fork 中操作时，把 `origin` 换成自己的 fork，并额外 fetch 上游分支。工作树有
   未提交改动时先记录补丁身份（`git diff | sha256sum`），不要把本地旧代码覆盖到远端更新上。
3. 准备隔离环境。源码、wheel、模型、日志和缓存放在 checkout 之外的 lab/state 目录；
   每个并行任务使用独立缓存。GPU 任务提交到调度器，不在登录节点执行；短任务优先，
   结束后确认 worker 与子进程退出。
4. 先复现再修改。记录最小命令、上游版本、框架 pin、设备、输入、期望结果和实际结果。
   没有复现记录的“修复”无法证明修的是哪个问题。

## 改哪里

| 问题 | 修改位置 | 必须带的证据 |
| --- | --- | --- |
| 缺少计算能力、结果错误、图/运行时缺陷 | Jittor 核心与对应后端 | 不依赖下游大模型的最小算子/梯度/运行时测试 |
| 公共 Torch 签名、对象身份或语义不兼容 | `compat/` | 公共 API 行为或结构回归 |
| 下游私有 API、插件、模型入口、版本差异 | 对应生态仓库 | 该仓的 host 测试与官方场景复验 |

不要为了绕过一个库而增加第二套数学实现、伪造版本号、替换全局框架身份或捕获所有异常。
需要新的公共接口时，先在核心或 `compat/` 定义并验证，再由下游集成使用。

## 改代码的硬约束

- 一个 PR 只处理一组相关改动，不做无关格式化；不提交生成文件、缓存、模型权重或日志。
- 保留上游源码与版本 guard；改动入口要有回滚/归属负向测试，证明 guard 真的会拦截不匹配
  的上游版本。
- 公共行为变化需要定向回归；涉及共享语义时同时覆盖 CPU 与所声明的加速后端。
- 下游 checkout 中的 `upstream/` 保持原样。适配代码放集成包内，不直接改上游源码树。
- 双语文档成对维护：`X.md` 与 `X.en.md` 同步修改。生成的支持/验证页不手改。
- 不使用宽泛 `except` 隐藏安装、注册、编译或后端错误。
- 只暂存本任务涉及的文件，不使用 `git add -A`。

## 验证阶梯

按改动影响逐级取证，后面的等级不能由前面的等级推导：

| 等级 | 回答的问题 | 典型入口 | 不能证明什么 |
| --- | --- | --- | --- |
| host/package | 集成包能安装、导入、通过自身契约测试 | `tools/run_host_tests.py`、`tools/check_package.py` | 数值、训练、真实设备 |
| 官方 L1 | 官方测试/示例在声明设备上实际跑通 | `tools/run_upstream_tests.py` 或该仓 gate 脚本 | 跨框架数值一致 |
| L2 数值 | 与独立原生 PyTorch 的数值对齐 | `tools/l2_parity.py compare` | 性能、整库覆盖 |
| 可训练 | 多步 loss、梯度与更新后参数轨迹 | 多步训练脚本 | 未执行的模型或 dtype |
| 真实设备 | 目标设备执行且无静默 fallback | 设备探针 + 实际 workload | 其他芯片 |
| 性能 | 同口径下比基线快 | 公平基准脚本 | 正确性 |

规则：

- L2 参考解释器必须是**独立原生 PyTorch 环境，不加载 shim**；固定相同上游版本、权重、
  输入和种子，比较前向输出、所请求的参数梯度与输入梯度，记录容差、非有限值和缺失项。
- 官方测试的 skip、xfail、收集错误和 fallback 计数都要记录；有跳过就不是完整通过。
- CPU 结果不授予 CUDA、ROCm 或 Ascend 支持。缺少硬件就如实记录，不用 skip 或导入成功代替。
- 性能结论必须先有同规格正确性证据。比较 Jittor 与 PyTorch 时使用同一张卡、同一分配、
  同 dtype（通常 fp32）、关闭 TF32、预热并同步、取多次迭代的中位数/p90；同时报告绝对
  时间和比值方向。
- 公平比较至少覆盖三组：Jittor 默认 vs PyTorch eager；Jittor 默认 vs PyTorch
  `torch.compile`；Jittor 重放/编译 vs PyTorch `torch.compile`。必须确认 `torch.compile`
  真的编译成功（Inductor/Triton 执行，无 graph break 静默回退），并区分首次编译成本与稳态。
  不要把“Jittor 优化路径 vs PyTorch eager”写成对 PyTorch 的总体加速比。
- 一个代表模型不等于整库；覆盖范围按功能、模型、dtype、设备和上游版本分别声明。

## 记录证据与支持页

下游仓库的证据模型通常是：`support/scope.json` 声明场景与设备，`support/tasks.json`
决定页面顺序，`support/results.json` 保存已审查的执行记录，`tools/support_matrix.py`
导入记录并生成 `docs/support*.md` 与 `docs/validation*.md`。

```bash
python tools/support_matrix.py --record "$STATE/<run>.json" \
  --case <case-id> --device <cpu|cuda|...> --hardware "<measured model>"
python tools/support_matrix.py --l2-record "$STATE/l2/report.json"
python tools/support_matrix.py --update
```

- 导入器通常要求：Jittor 身份正确、上游/框架源码与集成包版本匹配、通过节点非空、
  setup/teardown 成功、无 skip/xfail/收集错误、fallback 计数未变化、节点记录了真实设备驻留。
  `--hardware` 必须与执行记录采集到的字段完全一致。
- `support/tasks.json` 的键顺序是人工优先级，新增任务要显式放到正确位置；不要按名称或
  状态排序，也不要把单测排到示例后面。新增任务要写中英文名称并保持稳定锚点，验证页的
  链接不能因排序或改名失效。
- 只改 `scope.json`/`results.json`/`tasks.json` 后重新生成页面；不要手改生成的
  `docs/support.md` 或 `docs/validation.md`。中英文页面必须同时生成并保持一致。
- 状态语义：
  - **验证**：声明的范围在该设备上完整执行，证据绑定当前 pin。
  - **部分验证**：只覆盖了声明范围的一部分，或依赖尚未合并的 PR（默认会合并）。细节必须
    写明具体缺口或 PR，不能只写“部分支持”。
  - **阻塞**：有明确外部原因无法执行；写出原因和复现条件。
  - **不适用**：该场景没有这个设备维度或硬件类别不适用；写出理由。
  - **未验证**：还没有证据。
- 不要把本可完成的任务留在“部分验证”；也不要用“部分验证”掩盖失败。失败用例登记为
  finding，保留原验收等级，不静默删除。

## 提交前检查

```bash
git status --short
git diff --stat
git diff --check
```

然后再确认：

- [ ] 最小复现、根因和修复边界已写入 PR 描述。
- [ ] 定向测试、相关 `core`/`smoke` 层和所声明设备的测试已实际运行，结果与命令可复现。
- [ ] 证据绑定到当前 `compatibility.json` 的框架提交；换 pin 后已重跑受影响范围。
- [ ] 支持/验证页由 `support_matrix.py --update` 生成，中英文成对，没有手改状态。
- [ ] 文档、版本 guard、负向测试和包元数据已同步；没有碰无关文件。
- [ ] 暂存区只包含本任务路径；没有 token、日志、缓存、模型或本地绝对路径。
- [ ] 分支基于最新目标分支；冲突已在本地解决并复验。

## 提交与 PR

### 主仓改动

1. 在 fork 中从最新 `2.0-refactor` 建 task 分支；或基于 fork 的集成分支开发。
2. 修复独立可评审时，直接向 `Jittor/jittor:2.0-refactor` 开 PR，head 为
   `<fork-owner>:<branch>`。属于同一批集成工作时，先 PR 到 fork 集成分支，最后由集成
   分支统一开一个上游 PR。
3. 推送只推 fork：

   ```bash
   git push -u fork task/<slug>
   ```

4. 不要关闭、合并或改写集成分支的上游 PR；维护者合并后再同步下游 pin。

### 下游仓库改动

1. 从最新 `origin/main` 建 `task/<slug>`，只改本仓集成层，不把主仓源码复制进来。
2. 推送到 `origin` 并开 PR 到 `main`：

   ```bash
   git push -u origin task/<slug>
   ```

3. 必需检查与证据通过后可以合并；合并方式按仓库惯例（通常 squash）。合并后删除任务分支。
4. 下游 PR 的合并提交是本次集成的基线。如果本次改动包含框架修复，新的 pin 是**框架侧**
   的合并提交（fork 集成分支或上游），不是下游仓库自己的合并提交。把
   `compatibility.json` 的 `framework_source.repository` 与 `commit`（以及 `compat_commit`，
   如适用）更新到证据实际使用的框架提交，重跑受影响证据，再开 re-pin PR 或随下一次
   证据更新一起提交。pin bump 与功能改动尽量分开提交，便于回退和评审。

### 开 PR

有 `gh` 时可以直接创建；没有就 push 后在 GitHub 网页选择正确 base，粘贴
[PR 模板](references/pr-template.md)：

```bash
# 下游仓库
gh pr create --repo JittorEcosystem/<repo> --base main --head task/<slug> \
  --title "<type>: <imperative summary>" --body-file <pr-body.md>

# 主仓：head 必须是 fork 的 owner:branch
gh pr create --repo Jittor/jittor --base 2.0-refactor \
  --head <fork-owner>:task/<slug> \
  --title "<type>: <imperative summary>" --body-file <pr-body.md>
```

需要尽早跑 CI 时先开 draft（`--draft`）；PR 正文准备完整后再转 ready。PR 合并前不要
删除任务分支；合并后删除远端和本地分支，并记录合并 SHA。

### 提交信息

使用简明英文，一行说清动作，正文写问题、根因、改动和验证；一个提交只做一件事：

```text
compat: preserve meta-context buffers across empty_like materialization

The non-persistent rotary buffers stayed on CPU after device_map="cuda" ...
Root cause: ...
Fix: ...
Tests: python -m pytest ... (passed)
Limitations: ...
```

不要用 `update`、`fix bug`、`misc` 这类无法评审的标题。PR 标题与提交标题保持同一风格；
下游仓库可在标题末尾带 issue/PR 编号。

### PR 描述

使用 [PR 模板](references/pr-template.md)。最低限度包含：

- 问题与预期行为（含最小复现命令、设备、期望/实际结果）；
- 根因与实现边界（为什么改这一层，不改哪里）；
- 实际运行的测试、后端/环境、结果；证据位置与绑定的提交；
- 已知限制、skip、未覆盖的配置和后续工作；
- 对用户可见行为、兼容性和打包的影响；
- 回滚方式。

PR 描述本身是验收记录。不要把长日志、模型权重或缓存贴进仓库；原始产物放仓外，
在 PR 中写摘要和可复现命令。引用历史结果时使用固定提交链接，不把旧结果当当前验收。

### 评审与合并

- 等必需 CI 通过，修 CI 用新提交；不要通过禁用、跳过或放宽检查来“通过”。
- 评审期间不要强推已评审的共享分支。需要 rebase 时只用 `--force-with-lease`，且只对
  自己的 task 分支；合并后的历史不改写。
- 下游合并前确认：pin 正确、证据绑定当前提交、生成页是最新的、双语一致。
- 主仓 PR 由维护者合并；不要自行 merge，也不要把主仓改动直接 push 到上游。

## 回退与失败处理

- 已合并改动出问题时，用 revert PR 回退，不重写已共享历史；回退后重新打开原问题并附失败证据。
- 上游回退或 pin 变化后，下游 `compatibility.json` 回到可用的旧提交，重跑受影响证据，
  不保留失效的“已验收”状态。
- 修复被拒绝或暂时无法合并时，把任务标为“阻塞”或“部分验证”，写出 PR/issue 链接和
  未覆盖范围，不用旧证据冒充通过。

## 安全与仓库卫生

- GitHub 使用 SSH remote；token 只放凭据助手或环境变量，不能出现在 remote URL、命令输出、
  日志、文档或提交中。`git remote -v` 输出也要检查是否含凭据。
- 不提交 `.env`、私钥、内部主机名、个人主目录或设备编号；证据中的硬件只写公开型号。
- 原始日志、编译缓存、模型和 benchmark 数据留在 checkout 之外；仓库只保留源码、测试、
  公开文档和可复用工具。
- 并行任务使用独立 worktree、`JITTOR_HOME` 和端口；结束前清理自己的进程和临时目录，
  不干扰其他任务。

## 一次典型改动

### 只改下游适配层

1. 从 `origin/main` 切 `task/<slug>`，复现并确认问题在 adapter，不在核心或 compat。
2. 修改 adapter，补归属/回滚负向测试；跑 host 测试和该场景的官方 L1。
3. 需要数值、设备或性能结论时补 L2 与真实设备证据，用 `support_matrix.py` 导入。
4. 运行 `--update` 生成双语支持/验证页，检查 diff 只包含预期页面和证据文件。
5. 提交，push 到 `origin`，开 PR 到 `main`；CI 通过且证据齐全后 squash merge。
6. 删除任务分支。pin 没有变化时不需要 re-pin；若改了 pin，按下一节处理。

### 框架修复 + 下游 re-pin

1. 在主仓 fork 建 `task/<slug>`，最小复现后修核心或 `compat/`，补回归测试。
2. 跑定向测试与 `core`/`smoke` 层，必要时跑目标设备门禁；记录命令和结果。
3. push 到 fork，开 PR 到 fork 集成分支；合并后得到框架提交 F。
4. 在下游仓库把 `compatibility.json` 的 `framework_source.repository` 与 `commit`
   （以及 `compat_commit`）更新到 F，重跑受影响证据。
5. `support_matrix.py --update` 重新生成页面，开下游 PR；合并后记录下游基线。
6. 集成分支到上游的 PR 保持 open，由维护者合并；不要自行合并主仓 PR。

## 完成定义

一次生态库改动只有在以下条件都满足时才算完成：

- [ ] 问题有最小复现，修复在正确的层，且有回归测试。
- [ ] 声明设备上的官方场景、数值对齐（如适用）和性能（如适用）都有绑定当前提交的证据。
- [ ] 支持/验证页已重新生成，状态与证据一致，中英文成对。
- [ ] 下游 pin 已更新到包含修复的提交；主仓 PR 保持 open（若改的是主仓）。
- [ ] PR 描述包含命令、环境、结果、限制和回滚方式。
- [ ] 任务分支已清理，后续工作有 issue/PR 跟踪。
