# 仓库骨架与参考实现

## 建仓时交付

| 位置 | 内容 |
| --- | --- |
| `README.md`、`README.en.md` | 参考 vLLM 的首页结构。用一句话交代用途和官方入口，接上配套版本、已验范围、三步上手、文档导航、目录结构和许可证。 |
| `AGENTS.md`、许可证、`pyproject.toml`、`compatibility.json` | 维护边界、授权条款、可安装包和精确依赖。按需添加 `requirements/` 与打包清单。 |
| `jittor_<slug>/`、`tests/` | 集成入口和该库独有的适配。测试导入与启用、版本拒绝、注册归属和回滚，以及需要的专属行为。 |
| `upstream/` | 固定提交的测试及所需原件、来源锁和发现目录。锁记录仓库、版本、提交和文件 SHA-256。实际运行使用单独安装的固定上游包。 |
| `examples/` | 一两个最小接入示例，复用官方 API/CLI。连接真实使用场景时链接固定版本的官方示例。 |
| `support/` | `scope.json` 定义场景与设备，`tasks.json` 定义双语任务及顺序，`results.json` 保存已审查的证据摘要，`case.template.json` 指导新增场景。按需另列常用官方测试选择。 |
| `tools/` | 检查来源与包内容，运行 host 和选定官方测试，导入证据并生成页面，测量少数常用场景。 |
| `docs/` | 中英文配对的 `index`、`quickstart`、`upstream-guide`、`testing`、`support`、`validation`、`benchmarks`、`development`。 |
| `.github/workflows/` | PR 上跑可重复的 host、来源锁、生成页和 wheel/sdist 检查。数值与目标设备测试按实际资源配置 runner 或记录可复验的外部运行。 |

使用 [Transformers 固定目录](https://github.com/JittorEcosystem/jittor-transformers/tree/7537a6d4ad5be0eb636e2da736e561df4a91c9de)
核对目录职责，参考 [vLLM 固定首页](https://github.com/JittorEcosystem/jittor-vllm/blob/cae4464640e5570c09993790fd8ab1030c34c591/README.md)
组织 README。保留新库实际用到的文件。额外版本、历史回放、设备探针和训练验收工具随所声明的场景增加。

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
