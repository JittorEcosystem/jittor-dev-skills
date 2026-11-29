# 仓库骨架与参考实现

## 建仓时交付

| 位置 | 内容 |
| --- | --- |
| `README.md`、`README.en.md` | 严格对齐 `jittor-vllm` 首页结构（完整中英文模板见 [readme-template.md](readme-template.md)）：一句话交代用途和官方入口，接上版本与状态、三步上手、6 行文档导航、7 目录结构和许可证。 |
| `AGENTS.md`、`LICENSE.txt`、`pyproject.toml`、`MANIFEST.in`、`compatibility.json` | 维护边界、授权条款、可安装包、wheel/sdist 打包边界和精确依赖锁。按需添加 `requirements/`。 |
| `jittor_<slug>/`、`tests/` | 集成入口（`__init__.py` 导入无副作用，仅导出 `register`）与该库独有的适配。host 测试覆盖导入无副作用、版本拒绝、注册归属、回滚与打包/模板回归。 |
| `upstream/` | 固定提交的测试及所需原件、`lock.json`（记录仓库、版本、完整提交和逐文件 SHA-256）和发现目录 `catalog.json`。实际运行使用单独安装的固定上游包。 |
| `examples/` | 一两个最小接入示例，复用官方 API/CLI。连接真实使用场景时链接固定版本的官方示例。 |
| `support/` | `scope.json` 定义场景与设备，`tasks.json` 定义双语任务及人工优先级顺序，`results.json` 保存已审查的证据摘要，`case.template.json` 指导新增场景，`README.md`/`README.en.md` 说明本仓规则。 |
| `tools/` | 最小必选工具集：`upstream_inventory.py`、`support_matrix.py`、`run_host_tests.py`、`check_package.py`、`run_upstream_tests.py`，按需增加 `l2_parity.py`、`benchmark.py` 等。 |
| `docs/` | 中英文配对的 `index`、`quickstart`、`upstream-guide`、`testing`、`support`、`validation`、`benchmarks`、`development`。 |
| `.github/workflows/ci.yml` | PR 上以 `--no-deps` 安装锁定 `jittor-compat`（无需编译原生 Jittor），跑来源锁、生成页、host 合约与 wheel/sdist 检查。设备/数值测试按资源配置 runner 或记录可复验外部运行。 |

使用 [Transformers 固定目录](https://github.com/JittorEcosystem/jittor-transformers/tree/7537a6d4ad5be0eb636e2da736e561df4a91c9de)
核对目录职责，参考 [vLLM 固定首页](https://github.com/JittorEcosystem/jittor-vllm/blob/cae4464640e5570c09993790fd8ab1030c34c591/README.md)
组织 README。保留新库实际用到的文件。额外版本、历史回放、设备探针和训练验收工具随所声明的场景增加。

## 标准配置与入口模板

### 1. `pyproject.toml`（entry-point、精确 pin 与干净 wheel）

```toml
[build-system]
requires = ["setuptools>=61", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "jittor-<slug>"
version = "2.0.0.dev1"
description = "Version-pinned <upstream-pkg> integration for Jittor"
readme = "README.md"
requires-python = ">=3.10"
license = {file = "LICENSE.txt"}
dependencies = [
    "jittor @ https://codeload.github.com/Jittor/jittor/tar.gz/<framework-full-sha>",
    "jittor-compat @ https://codeload.github.com/Jittor/jittor/tar.gz/<framework-full-sha>#subdirectory=compat",
    "<upstream-pkg>==<upstream-version>",
]

[project.urls]
Repository = "https://github.com/JittorEcosystem/jittor-<slug>"
Issues = "https://github.com/JittorEcosystem/jittor-<slug>/issues"

[project.entry-points."jittor.module_patches"]
jittor_<slug> = "jittor_<slug>:register"

[tool.setuptools]
include-package-data = false

[tool.setuptools.packages.find]
where = ["."]
include = ["jittor_<slug>*"]
exclude = ["*.tests", "*.tests.*"]
namespaces = false

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = [".", "tests"]
addopts = "--strict-markers --strict-config -p no:cacheprovider"
xfail_strict = true
```

### 2. `MANIFEST.in`（wheel vs sdist 边界）

- **wheel（`.whl`）**：仅包含 `jittor_<slug>/*.py`，不得打入 `tests/`、`tools/`、`docs/`、`support/`、`upstream/`（由 `include-package-data = false` 与 `tools/check_package.py` 强制校验）。
- **sdist（`.tar.gz`）**：包含全部源码与可审计原件（文档、锁、测试、工具、支持记录）：

```text
include README.md README.en.md LICENSE.txt AGENTS.md compatibility.json
recursive-include jittor_<slug> *.py
recursive-include tests *.py *.md
recursive-include tools *.py
recursive-include docs *.md
recursive-include support *.json *.md
recursive-include upstream *
recursive-include examples *.py *.md
global-exclude *.py[cod]
```

### 3. 统一最小 `compatibility.json` Schema

新仓采用扁平、机器可直接校验的最小格式（与 `pyproject.toml`、运行时 `SUPPORTED_VERSIONS` 及 `upstream/lock.json` 保持单点一致）：

```json
{
  "schema_version": 1,
  "package": "jittor-<slug>",
  "module": "jittor_<slug>",
  "version": "2.0.0.dev1",
  "framework_source": {
    "repository": "https://github.com/Jittor/jittor",
    "commit": "<framework-full-sha>",
    "version": "2.0.2",
    "compat_commit": "<framework-full-sha>"
  },
  "upstream": {
    "package": "<upstream-pkg>",
    "default_version": "<upstream-version>",
    "admitted_versions": ["<upstream-version>"],
    "source_commit": "<upstream-full-sha>"
  },
  "entry_point": "jittor_<slug>",
  "validation": {
    "host": "controlled-fixture contracts",
    "cpu_numerics": "unverified",
    "cuda": "unverified",
    "rocm": "unverified",
    "ascend": "unverified"
  }
}
```

### 4. `jittor_<slug>/` 最小入口契约

- `jittor_<slug>/__init__.py` 只导出 `register`，导入包本身**不得**修改 `sys.modules`、触发 patch 或导入重型运行时：
  ```python
  """Optional integration; importing this package activates nothing."""
  from .adapter import register

  __all__ = ["register"]
  ```
- `jittor_<slug>/adapter.py` 提供 `register(register_module_patch)`：
  - 需要私有 patch 时：每个 patch 使用 `@required_patch` + `require_version("<upstream-pkg>", SUPPORTED_VERSIONS)` 校验实际导入的 `module.__version__`（读取 `getattr(module, "__version__", None)` 以兼容 `_LazyModule`，剔除 `+local` 后缀，不匹配时抛出 `UnsupportedAdapterVersion`），并通过 `jittor.compat.module_patcher.patch_method(owner, name, value, expected=expected)` 完成可回滚替换。
  - 首版暂不需要私有 patch（纯 `jittor-compat` 即可运行）时：`register(register_module_patch)` 仍注册一个只执行 `require_version(...)` 的轻量入口守卫（或声明式无操作守卫），保持 `jittor.module_patches` 契约与 host 测试统一。

### 5. 最小 `tools/` 与 `.github/workflows/ci.yml`

| 脚本 | 职责 |
| --- | --- |
| `tools/upstream_inventory.py` | 校验 `upstream/lock.json` 与 `upstream/` 下所有快照文件的逐文件 SHA-256 及版本一致性 |
| `tools/support_matrix.py` | 校验 `support/{scope,tasks,results}.json` 并生成/校验双语 `docs/support*.md` 与 `docs/validation*.md` |
| `tools/run_host_tests.py` | 不依赖真实 GPU/原生编译，运行 host 合约测试（无副作用导入、版本拒绝、patch 归属与回滚、模板回归） |
| `tools/check_package.py` | 校验 `pyproject.toml` 元数据、`jittor.module_patches` 入口，以及 wheel/sdist 文件边界 |
| `tools/run_upstream_tests.py` | 在真实已安装的上游包 + Jittor 环境下运行选定官方用例并导出结构化证据 JSON（输出到仓外 `$STATE`） |
| `tools/l2_parity.py`（适用时） | 与独立原生 PyTorch（无 shim）在同版本/权重/输入/设备上做前向与反向数值对拍 |

最小无 GPU CI（`.github/workflows/ci.yml`）无需编译原生 Jittor，直接安装锁定 `jittor-compat` 跑 5 步检查：

```yaml
name: Host contracts and packaging
on: [push, pull_request, workflow_dispatch]
permissions:
  contents: read
jobs:
  host:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - uses: actions/setup-python@v6
        with:
          python-version: '3.11'
      - run: python -m pip install pytest numpy build setuptools wheel
      - name: Install pinned frontend without importing native runtime
        run: python -m pip install --no-deps 'jittor-compat @ https://codeload.github.com/Jittor/jittor/tar.gz/<framework-full-sha>#subdirectory=compat'
      - run: python tools/upstream_inventory.py
      - run: python tools/support_matrix.py
      - run: python tools/run_host_tests.py
      - run: python -m build --outdir "$RUNNER_TEMP/artifacts"
      - run: python tools/check_package.py "$RUNNER_TEMP/artifacts"
```

## 一条任务记录怎么落地

1. 从固定提交选取官方入口。例如 Transformers 将 [文本生成示例](https://github.com/huggingface/transformers/tree/0a2757da521a7a49b8143d9e0c938f08747d682e/examples/pytorch/text-generation)
   单列为任务，官方单测作为首行。模型注册表可为任务提供模型候选，选择的代表配置写在验证页。
2. 给任务稳定 ID、中英文名和官方路径。声明要验证的模型或配置、输入大小、精度、真实设备
   及验收标准。新增设备槽位起始为未验证。纯推理可以注明反向不适用，训练需说明完整梯度
   和多步状态、任务质量的检查范围。
3. 证据摘要绑定 adapter 源码、上游与框架 pin、实际安装身份、测试节点、设备及结果。
   官方测试通过数按实际执行的节点计算，收集未执行和跳过单列。用对应检查器拒绝过期
   状态与失配证据。生成双语 `docs/support*.md` 和 `docs/validation*.md`，
   前者供查询状态，后者保留具体配置、结果及限制。Git 跟踪变更，原始日志、模型、
   缓存和测速结果留在仓外。
   [Transformers 支持记录规范](https://github.com/JittorEcosystem/jittor-transformers/blob/7537a6d4ad5be0eb636e2da736e561df4a91c9de/support/README.md)
4. 只为常用任务提供基准。例如生成库测短输入长输出和长输入短输出，分别记录首 token 延迟、
   解码延迟、吞吐或峰值显存。用相同模型、权重、输入、dtype、设备与执行模式配对比较，
   区分冷启动与预热稳态。普通执行与图重放各自独立报告。
   [Transformers 测速入口](https://github.com/JittorEcosystem/jittor-transformers/blob/7537a6d4ad5be0eb636e2da736e561df4a91c9de/docs/benchmarks.md)

## 检查入口示例

以下是 Transformers 的实际入口。从对应 checkout 执行，依赖准备见
[开发指南](https://github.com/JittorEcosystem/jittor-transformers/blob/7537a6d4ad5be0eb636e2da736e561df4a91c9de/docs/development.md)。
新仓实现相应检查，工具路径和参数按本仓定义。`ARTIFACT_DIR` 指向仓外的空输出目录。

~~~bash
python tools/upstream_inventory.py
python tools/support_matrix.py
python tools/run_host_tests.py
python -m build --outdir "$ARTIFACT_DIR"
python tools/check_package.py "$ARTIFACT_DIR"
~~~

官方用例可从一个有界的 smoke 选择开始。完成配套安装和
[测试依赖准备](https://github.com/JittorEcosystem/jittor-transformers/blob/7537a6d4ad5be0eb636e2da736e561df4a91c9de/docs/testing.md)
后，将原始报告写到仓外的 `STATE`。例如：

~~~bash
python tools/run_upstream_tests.py --backend jittor --device cpu \
  --suite smoke --evidence "$STATE/official-smoke.json"
~~~

再按场景复验需要声明的芯片、数值和训练行为。轮换版本或设备时，复用测试配方并重新执行受影响的验收。
