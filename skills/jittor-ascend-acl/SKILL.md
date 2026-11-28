---
name: jittor-ascend-acl
description: 面向昇腾 Ascend NPU（ACL / ACLNN / HCCL）后端开发：无 CANN 主机上的桩语法与 launcher ABI 检查、设备包装层静态调用等价对比，以及真实多卡 HCCL 通信与同步策略验收。
---

# 昇腾 Ascend 后端（ACL / HCCL）静态检查与实卡验收

## 何时使用 / 何时不用
- **使用**：修改 `backends/acl/`、`backends/comm/hccl/` 或昇腾算子包装/同步策略；仅在涉及 Ascend/ACL/HCCL 时启用。
- **不用**：CUDA/CPU/ROCm 改动（非昇腾任务无需加载本技能）；常规跨后端数值对拍（用 [jittor-parity-and-semantics](../jittor-parity-and-semantics/SKILL.md)）。

## 1. 无 CANN 主机的 ACL 语法与 Launcher ABI 检查

使用 [make_cann_stub.py](https://github.com/Jittor/jittor/blob/2.0-refactor/tools/build/acl/make_cann_stub.py) 与
[syntax_check.py](https://github.com/Jittor/jittor/blob/2.0-refactor/tools/build/acl/syntax_check.py)（参数先查 `--help`，`jittor.compiler.cache_path` 与 Python include 从当前解释器取得）：

```bash
python tools/build/acl/syntax_check.py \
  --repo "$PWD" --jittor-cache "$JITTOR_CACHE" --python-include "$PYTHON_INCLUDE" \
  --stub "$RUN_DIR/cann-stub" --cuda-include "$CUDA_INCLUDE" --check-launchers \
  backends/acl/kernels/native/where_op_acl.cc
```

- 桩的 `aclnn*GetWorkspaceSize` 为 variadic：能查 Jittor 侧语法与类型连接，**不能**校验真实 SDK 参数个数与类型；execute launcher 必须看到 `ok launcher ABI` 及非零匹配数。
- x86 宿主可将 `__fp16` 映射为 `_Float16` 解析存储类型；真实 SDK 编译链接与设备数值须另行实卡验收。

## 2. ACL 包装层重构的静态调用等价检查

1. 在独立基线快照与候选中核对同一组 launcher、workspace query 与资源释放路径的实参顺序、dtype/shape、指针来源、stream、workspace、错误处理及异步存活期。
2. 辅助对比工具：[acl_launch_program.py](https://github.com/Jittor/jittor/blob/2.0-refactor/tools/build/acl_launch_program.py)：
   ```bash
   python tools/build/acl_launch_program.py "$BASELINE_TREE" "$PWD"
   ```
   该工具只比对提取出的 query/execute token、失败处理与同步策略，**不替代**全部实参和生命周期核对；需用故意错位参数的隔离负例证明检查有鉴别力，再跑真实 SDK 编译与设备用例。

## 3. 延伸参考（按需读取）
- 真实多卡 Ascend HCCL 初始化、四算子数值/竞态验收与 `full` vs `stream-order` 同步策略：[hccl-on-device.md](references/hccl-on-device.md)
