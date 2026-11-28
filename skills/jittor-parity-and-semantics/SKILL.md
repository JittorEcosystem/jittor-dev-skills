---
name: jittor-parity-and-semantics
description: 定位原生或 compat 算子、自动微分、优化器逐步更新与 Torch checkpoint storage/stride 的数值与语义差异，构造独立参考并拒绝缺失、非有限或静默零梯度结果。
---

# 数值、梯度、优化器与 Checkpoint 独立对拍

## 何时使用 / 何时不用
- **使用**：排查前向/反向数值误差、输入污染、梯度静默消失、反向可达性查询、优化器多步状态漂移，或 checkpoint 读取后的 storage/stride/别名/dtype 错误。
- **不用**：只查 Torch compat API 对象身份或空操作实现（用 [jittor-torch-compat](../jittor-torch-compat/SKILL.md)）；性能瓶颈归因（用 [jittor-performance-engineering](../jittor-performance-engineering/SKILL.md)）。

## 1. 固定参考合同（拒绝假绿）
- 输入、权重、dtype、设备、随机种子、loss 与梯度目标保存为固定 fixture；原生 Jittor、`compat` 与真实 PyTorch 使用**独立解释器**，并核对每个进程实际导入来源。
- 逐项核对输出与所有请求的梯度：缺失、形状不符、非有限值（NaN/Inf）各自显式失败；用非均匀 loss 种子避免全一求和掩盖置换错误；使用逐元素 `atol`/`rtol`（全局归一化误差仅作辅助诊断）。
- 先验前向再验一阶/二阶导数；`tests/_helpers/gradcheck.py` 仍调用 Jittor 前向，前向未证实时须用独立 NumPy `float64` 参考或中心差分（参考 `tests/ops/test_gradcheck_oracle.py`）。

## 2. 易漏语义与梯度静默核对
- **输入污染**：执行前拷贝输入，强同步输出后再回读输入并交换读回顺序，同时覆盖 basic view、高级索引 copy 与非 view 对照。
- **特殊算子边界**：`reindex` 与 `reindex_reduce` 形状角色相反；`numpy_code` 设备模式可能走 CuPy；QR/SVD 按重构、正交性与符号/相位不变量比较；`float64` 显式校验未被默认窄化；fast-math 下单独测 NaN/Inf 传播。
- **梯度可达性一致性**（对照 `src/core/grad.h`）：同时覆盖 (1) Var `stop_grad` 与 `requires_grad_disabled`、(2) 算子级 `stop_grad`、(3) 负索引控制依赖边不传梯度、(4) 构图时冻结的 `requires-grad-disabled` 边。回归入口：`tests/core/test_backward_leaf_query.py`、`src/tests/test_backward_leaf.cc`。
- CPU 结果不能外推加速设备；目标设备须验证真实驻留与零 fallback。

## 3. 延伸参考（按需读取）
- 多步训练、梯度累积、裁剪、参数组与 AdamW/SGD 状态逐项对拍：[optimizer-diffing.md](references/optimizer-diffing.md)
- Torch checkpoint 与张量转换的 storage/stride/别名/dtype 验证：[checkpoint-stride-oracle.md](references/checkpoint-stride-oracle.md)
