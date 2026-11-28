# 生态仓库 Support / Validation 模板与证据契约

各 `JittorEcosystem/jittor-*` 仓库共用同一套支持矩阵与验证页生成规范（参考 vLLM 模板），
避免在十余个下游仓库的 `AGENTS.md` 中重复维护同一套格式说明。单个仓库的专属目录分组脚本
（如 `tools/example_tasks.py`、`tools/task_groups.py`、`tools/task_sources.py`）和展示设备集合，
以该仓自己的 `AGENTS.md` 与 `support/README.md` 为准。

## 1. 数据流与单一真源

```text
support/scope.json      声明场景、官方路径与设备维度
support/tasks.json      唯一的人工优先级顺序 + 中英文语义任务名
support/results.json    已审查的执行证据摘要（绑定当前 pin 与硬件）
        │
        ▼  python tools/support_matrix.py --update
docs/support.md + docs/support.en.md          对外支持矩阵（精简导航，禁手改）
docs/validation.md + docs/validation.en.md    详细配置、执行记录与限制（禁手改）
```

导入新证据的典型命令（参数以目标仓 `tools/support_matrix.py --help` 为准）：

```bash
python tools/support_matrix.py --record "$STATE/<run>.json" \
  --case <case-id> --device <cpu|cuda|...> --hardware "<measured model>"
python tools/support_matrix.py --l2-record "$STATE/l2/report.json"
python tools/support_matrix.py --update
```

## 2. 结构与排序硬规则

1. **首行固定为单测**：第一行永远是单一的 `unit-tests` 行，其余行为语义明确的官方示例/任务；
   不得为内部 CLI、源码模块、诊断脚本或 helper 文件单独建行，也不得按模型/设备变体拆成多行。
2. **`support/tasks.json` 键序即唯一人工优先级**：
   顺序为「单测 → 常用核心工作流 → 主流扩展 → 分布式规模化 → 专项性能/集成」。
   新增任务必须显式放到评审后的位置；**禁止按字母表、路径或验证状态排序**。重排时保持任务 ID、
   来源覆盖、稳定锚点与既有证据不变。
3. **按语义场景分组，不为集合目录建任务**：
   `examples/pytorch`、`examples/by_feature` 等集合父目录只是导航，不是验收任务；
   扁平脚本按语义场景选用真实代表文件并把同场景的模型/设备/启动器变体归入同一任务，
   新发现的官方脚本必须显式归类，禁止漏掉或跨任务混并。
4. **本地示例不冒充官方目录**：
   本仓自建的最小集成示例保持独立锚点与证据，位于官方示例支持表之外，不得用本地示例结果提升官方目录状态。

## 3. 展示设备与证据设备分离

- **公开支持矩阵**通常展示目标加速器列（如 CUDA / ROCm / Ascend；部分 CPU 优先仓展示 4 列），
  每行通过设备链接指向验证页的稳定任务锚点。
- **验证记录、scope 与 runner 保留 CPU**：CPU 是内部回归与数值对照路径，不是每条加速器示例的
  前置条件；目标加速器验收要求与独立原生 PyTorch 在**同一加速器**上直接对拍并满足数值、梯度、
  设备驻留与零 fallback 要求。
- **省略空 CPU 占位符**：验证页仅在某任务存在已记录的 CPU 选择、状态或运行记录时才渲染 CPU 行；
  无 CPU 记录时不显示空白占位，已有 CPU 测试与对照记录仍完整校验并保留。

## 4. 状态语义与导入器校验

| 状态 | 准入条件 | 禁止用法 |
| --- | --- | --- |
| **验证（verified）** | 声明范围在目标设备完整执行，证据绑定当前 `compatibility.json` pin，无 skip/xfail/收集错误，fallback 计数未变 | 不得以导入成功、host 合约或旧 pin 结果冒充 |
| **部分验证（partial）** | 仅覆盖声明范围子集，或依赖尚未合入的框架 PR；细节必须写清具体缺口或 PR 链接 | 不得只写“部分支持”，不得用来掩盖失败或偷懒跳过可完成任务 |
| **阻塞（blocked）** | 存在明确外部前置障碍无法执行；写明原因与复现/解除条件 | 不得无原因长期挂起 |
| **不适用（n/a）** | 该场景无该设备或硬件类别维度；写出理由 | 不得用来隐藏未测设备 |
| **未验证（unverified）** | 尚未收集到所声明深度的证据 | — |

导入器默认校验：Jittor 身份正确、上游/框架源码与集成包版本一致、通过节点非空、setup/teardown 成功、
无 skip/xfail/收集错误、fallback 未增长、真实设备驻留，且 `--hardware` 与采集字段完全一致。
失败用例必须保留为 finding，不静默删除；修改模板或证据后必须运行生成页一致性检查与 host 模板回归测试。
