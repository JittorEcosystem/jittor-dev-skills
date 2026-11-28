# 证明门禁确实执行了（防假绿与结论对比）

## 1. 验证证据底线
- 记录源码 SHA、dirty 补丁、解释器与每个子进程/rank 的实际包路径；源码测试和 wheel 测试分开记录。
- 用维护中的 runner 选择 native / Torch 模式，核对实际收集集；仅 `--collect-only` 不证明执行。
- 保存退出码、收集的 nodeid、每个 setup/call/teardown 结论和 skip 原因。非零退出、worker 崩溃、超时或缺少结论都不能因部分用例通过而算整轮通过。
- `xfail` 与环境 `skip` 分开统计；严格 `xfail` 的意外通过必须暴露。硬件验收要求目标用例实际运行，不能以 skip 或导入成功代替。
- 冷缓存与热缓存结果不直接混比；记录配置指纹与是否发生编译。

## 2. 两轮门禁精确比对

使用 [gate_conclusion_diff.py](https://github.com/Jittor/jittor/blob/2.0-refactor/tools/gate_conclusion_diff.py) 记录并比对两轮结论：

```bash
python tools/gate_conclusion_diff.py record --out "$run_root/baseline.json" -- <pytest参数>
python tools/gate_conclusion_diff.py compare "$run_root/baseline.json" "$run_root/candidate.json"
```

- 在基线与候选各自目录调用各自脚本（`record` 以脚本所在仓为工作目录），核对测试路径与 `JITTOR_SOURCE_ROOT`。
- 新增用例通过 `--expect-new NODEID` 显式声明，不靠通过数/失败数总量推断等价。
- 串行改为 xdist 时同时核对收集集与结论集；汇总必须来自 worker 回传，而非 controller 本地空集合（回归见 `tests/structure/test_gate_conclusion_record.py`）。
- 基线也失败时，先在同输入、同模式、同缓存温度下核对具体失败，不自动归为“历史问题”。
