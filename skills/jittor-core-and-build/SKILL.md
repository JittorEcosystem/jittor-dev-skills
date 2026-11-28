---
name: jittor-core-and-build
description: 修改 Jittor C++ 核心、构建系统、配置指纹、CPU PCH、CAS 共享缓存、Tier-0 元算子、进程内 NVRTC 或 pyjt 绑定时，验证实际重编产物、冷暖缓存、错误归属与双模式编译安全。
---

# 核心构建、分层 JIT、缓存与 PyJT 绑定验证

## 何时使用 / 何时不用
- **使用**：改动 `src/`、`python/jittor/build/`、`src/codegen/`、`src/runtime/tier0_ops.*`、`src/bindings/pyjt/`，或排查编译失败归属、缓存串用、导入耗时与 ABI 指纹问题。
- **不用**：纯 Python 算子数值对拍（用 [jittor-parity-and-semantics](../jittor-parity-and-semantics/SKILL.md)）；图存活性与内存别名诊断（用 [jittor-graph-and-memory](../jittor-graph-and-memory/SKILL.md)）。

## 1. 重编产物与配置隔离

先按 [jittor-env-and-gates](../jittor-env-and-gates/SKILL.md) 准备独立状态目录，记录源码 SHA、编译器/SDK 版本、实际 `jittor.__file__` 与 `jittor.compiler.cache_path`（MPI、CUDA、ACL 与环境变量均会改变配置指纹）。

| 改动类型 | 必须运行的验证 |
| --- | --- |
| `src/` C++ 算子或头文件 | 串行导入确认改动编入实际加载库；同时校验 CUDA 与 CPU-only 宏编译 `-Wall -Werror` 零新增告警；新增仅源码文件后运行 `python tools/build/generate_manifest.py` |
| 缓存键 / PCH / 共享缓存 / `JT_FAST_DEV` | 全新缓存冷编 + 同配置热复用 + 切换 flag 隔离验证（详见 [shared-cache-pch.md](references/shared-cache-pch.md)） |
| Tier-0 / NVRTC / `jit_cache_map` | `JT_JIT_TIER=1|0|auto` × `JT_USE_NVRTC=0|1` 回归矩阵与 ASan 并发读写测试（详见 [tiered-jit-nvrtc.md](references/tiered-jit-nvrtc.md)） |
| `pyjt` 生成器或对象绑定 | 核对真实生成代码签名、引用计数与异常翻译（详见 [pyjt-bindings.md](references/pyjt-bindings.md)） |
| 并行编译或编译锁 | 受控并发 worker 退出码、锁释放与错误准确归属（详见 [compile-failure-attribution.md](references/compile-failure-attribution.md)） |

- 仅对维护入口明确识别的 `JIT_UTILS_UPDATED_EXIT_CODE` 按协议重试；普通编译失败必须完整保留诊断。
- 导入耗时拆分使用 [measure_import_cost.py](https://github.com/Jittor/jittor/blob/2.0-refactor/tools/build/measure_import_cost.py)（设置 `EXPECT_JITTOR_SRC="$PWD/python"` 并将 `--json` 写至 lab）；冷首次编译与热稳态导入分开报告。

## 2. 延伸参考（按需读取）
- Tier-0 元算子、异步晋升与进程内 CUDA NVRTC 验坑：[tiered-jit-nvrtc.md](references/tiered-jit-nvrtc.md)
- CPU PCH、CAS 共享缓存（`JITTOR_SHARED_CACHE`）与 `JT_FAST_DEV` 安全性验收：[shared-cache-pch.md](references/shared-cache-pch.md)
- PyJT 绑定生成与对象生命周期核查：[pyjt-bindings.md](references/pyjt-bindings.md)
- 并行 JIT 编译失败归属验证：[compile-failure-attribution.md](references/compile-failure-attribution.md)
