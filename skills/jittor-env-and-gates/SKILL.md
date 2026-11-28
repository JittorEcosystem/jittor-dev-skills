---
name: jittor-env-and-gates
description: 为源码、wheel、worktree、单测或性能验证准备隔离状态目录，核对门禁收集集、skip、执行结论与 core/smoke/full 算术预算。用于开工配环境、避免缓存串用和排查门禁假绿；不替代具体硬件安装指南。
---

# 隔离验证环境与门禁核验

## 何时使用 / 何时不用
- **使用**：新开任务准备隔离 worktree 与 `JITTOR_HOME`、区分源码/wheel 导入来源、核对门禁是否真实执行无漏跑、调整 `tests/_helpers/tiers.py` 预算。
- **不用**：安装系统驱动/CUDA/CANN（看主仓[安装指南](https://github.com/Jittor/jittor/blob/2.0-refactor/docs/getting-started/installation.md)与[平台支持](https://github.com/Jittor/jittor/blob/2.0-refactor/docs/guides/hardware/platform-support.md)）。

## 1. 为每次运行分配仓外隔离状态

```bash
export JITTOR_LAB_ROOT="${JITTOR_LAB_ROOT:-$(cd .. && pwd)/jittor-lab}"
run_root="$JITTOR_LAB_ROOT/_state/<topic>/<run>"
mkdir -p "$run_root/jit" "$run_root/tmp" "$run_root/xdg-cache" "$run_root/logs"
export JITTOR_HOME="$run_root/jit"
export TMPDIR="$run_root/tmp"
export XDG_CACHE_HOME="$run_root/xdg-cache"
export PYTHONDONTWRITEBYTECODE=1
```

- 默认保留用户 `HOME`；仅测试“全新主目录行为”时为该子进程单独覆写 `HOME`。
- 首次 JIT/扩展编译**串行**完成；单测与 benchmark 绝不共享编译缓存。
- 并行任务一任务一 worktree（`$JITTOR_LAB_ROOT/worktrees/`）、独立缓存、独立设备；清理缓存前先确认本任务 worker 已退出，**绝不对未校验非空与前缀的动态变量执行删除**。

## 2. 证明解释器与包来源

| 验证对象 | 隔离方式 | 必须留存的证据 |
| --- | --- | --- |
| 当前源码 checkout | 走仓库测试入口或设 `PYTHONPATH="$PWD/python"` | 提交 SHA、dirty 状态、子进程 `jittor.__file__` |
| 构建出的 wheel | 在 lab 内独立环境安装 wheel、清除源码路径、从 checkout 外运行 | wheel 构建提交、安装包版本、实际导入路径 |

- `PYTHONPATH` 不能安装独立的 `jittor-compat`；需 Torch 前端时按安装指南安装配套包。
- 核对命令：`python -c 'import sys, jittor; print(sys.executable); print(jittor.__file__)'`（子进程与各 rank 均需核对）。

## 3. 使用维护中的门禁入口

```bash
JITTOR_LAB_ROOT="$run_root/suite" python tools/run_test_suite.py --tier core --backend cpu
```

runner 会将 `JITTOR_HOME`/`TMPDIR` 重设到其 `JITTOR_LAB_ROOT/_state/test-suite/`，因此并发或基线/候选任务必须传入各自不同的 `JITTOR_LAB_ROOT`。

## 4. 延伸参考（按需读取）
- 核对两轮门禁 nodeid/结论差异、识别少跑与假绿：[gate-verification.md](references/gate-verification.md)
- 调整 `tests/_helpers/tiers.py` 选择表、xdist 并行与算术预算：[gate-tier-budget.md](references/gate-tier-budget.md)
