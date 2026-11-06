# PR 描述模板

复制下面的结构，按改动类型保留需要的段落。删除未使用的提示文字，不要把模板原样提交。
标题使用 `<type>: <imperative summary>`，例如 `compat: accept randint high=/size=` 或
`support: re-pin to the merged framework head`。

```markdown
## Problem

<!-- 最小复现：命令、上游版本、框架 pin、设备、输入、期望结果、实际结果。 -->
<!-- 失败的 issue/日志摘要放在这里，原始日志留在仓库外。 -->

## Root cause and boundary

<!-- 哪一层出了问题：核心、compat 还是下游 adapter。为什么在这个层修，不改哪里。 -->
<!-- 若只是规避，说明为什么不是根因修复。 -->

## Changes

<!-- 按文件/模块列出行为变化。一个 PR 只做一组相关改动。 -->
<!-- pin bump、功能改动和文档生成尽量分开提交。 -->

## Verification

Environment:

- framework commit / compat commit:
- downstream commit:
- upstream package version:
- device / hardware model:
- Python / scheduler / relevant flags:

Commands and results:

| Check | Command | Result | Device |
| --- | --- | --- | --- |
| host/package | `python tools/run_host_tests.py` | 132 passed | CPU |
| official L1 | `python tools/run_upstream_tests.py ...` | ... | ... |
| L2 parity | `python tools/l2_parity.py compare ...` | ... | ... |

<!-- 写明实际执行了多少节点，是否有 skip/xfail/收集错误，fallback 计数是否变化。 -->
<!-- 没有执行的配置明确写“未覆盖”，不要留空让读者猜测。 -->

## Evidence and support pages

- Evidence record(s):
- Bound framework commit:
- Generated pages: `docs/support.md`, `docs/support.en.md`, `docs/validation.md`, `docs/validation.en.md`
- Status change: unverified -> verified (case / device)

<!-- 支持页必须由 tools/support_matrix.py --update 生成；不要手改状态。 -->
<!-- 换 pin 后旧证据失效，列出重跑范围。 -->

## Compatibility and impact

<!-- 公开 API、对象身份、dtype/device 行为、打包边界、上游版本范围。 -->
<!-- 对用户可见的变化是否更新了双语文档。 -->

## Known limitations and follow-up

<!-- 未覆盖的模型、dtype、芯片、skip 项、依赖的未合并 PR。 -->
<!-- 每项给 issue/PR 链接；不要用“部分支持”代替具体说明。 -->

## Rollback

<!-- revert 这个 PR 是否安全；是否需要同时回退 pin 或重建缓存。 -->

## Checklist

- [ ] Minimal reproduction and root cause are recorded above.
- [ ] The fix is in the correct layer (core / compat / downstream adapter).
- [ ] Focused regression tests were added or updated.
- [ ] Declared-device tests actually ran; skips and fallbacks are reported.
- [ ] Numeric/performance claims are backed by the stated evidence and fair baselines.
- [ ] Evidence is bound to the current framework pin; affected runs were repeated after any pin change.
- [ ] Support/validation pages were regenerated, not hand-edited; zh/en stay paired.
- [ ] No credentials, raw logs, caches, models, or local absolute paths are included.
- [ ] Main-repository changes are PR-only and were not pushed to `Jittor/jittor`.
```

## 性能 PR 追加

- 硬件与分配方式、dtype、TF32 状态、warmup/同步方式、迭代次数、统计量（median/p90）。
- 三组对照：Jittor 默认 vs PyTorch eager；Jittor 默认 vs `torch.compile`；
  Jittor 重放/编译 vs `torch.compile`。
- 证明 `torch.compile` 实际编译（后端、是否有 graph break/回退），区分首次编译与稳态。
- 先列正确性证据，再列速度；比值写明方向（J/T 或 T/J）。

## 支持页/re-pin PR 追加

- 新 pin 的完整提交 SHA 和它包含的修复 PR。
- 重跑了哪些 case/device，哪些沿用旧证据以及为什么仍然有效。
- `support/results.json` 中没有被新证据覆盖的条目是否已失效并移除。
