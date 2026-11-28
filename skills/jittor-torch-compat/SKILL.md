---
name: jittor-torch-compat
description: 修改 compat/ 中 Torch API 对象归属、将 installer 动态闭包提升为模块级对象，或审计 Torch compat 空操作（noop）与对象身份契约时使用。
---

# Torch 兼容层 API 归属提升与空操作审计

## 何时使用 / 何时不用
- **使用**：重构 `compat/torch/installers/` 闭包、提升一族 Torch API 为规范模块级对象、核查 `compat/` 是否存在静默 noop 或错误身份包装。
- **不用**：算子前向/反向数值误差定位（用 [jittor-parity-and-semantics](../jittor-parity-and-semantics/SKILL.md)）；决定问题该改主仓还是下游仓（用 [jittor-ecosystem-workflow](../jittor-ecosystem-workflow/SKILL.md)）。

## 1. 一族 API 的模块级归属提升
1. 以同一语义族为边界，列全公开名称、唯一物理实现所有者、导出/安装点与真实状态依赖。
2. 提升到模块级的函数/类不得丢失原闭包捕获的状态，也不得把每次安装的私有状态错变成进程全局共享。
3. installer 只负责绑定已有对象；验证多次安装、多入口导出时的对象 `identity`、`__module__` 与 pickle 路径。
4. `device`/`dtype` 等参数必须传递到实际执行，不能仅保留签名占位；涉及张量必须补 `compat/tests/torch/` 行为回归并跑 `compat/tests/structure`。
5. 审计工具：[count_installer_closures.py](https://github.com/Jittor/jittor/blob/2.0-refactor/tools/lint/count_installer_closures.py)（AST 统计 installer 内 `def`/`class`/`lambda`，完整审计用默认值；计数归零不代表语义正确，也不构成 API 支持表）。

## 2. 静默空操作（noop）审计
1. 从当前 `compat/` 导出与实现定位候选（`pass`、直接返回 `self` 或常量），按公开 API 合同区分“合法 identity”、“显式不支持”与“误导性 noop”。
2. 为每个候选构造**必须观察到状态/数值变化**的输入（非默认 `device`/`dtype`、非平凡 shape、参数原地更新或异常边界）；输入本身无需变化时 noop 也会假通过。
3. 与独立真实 PyTorch 对比行为、返回值与对象身份；不支持的功能必须抛出可辨识错误或明确文档限制，禁止挂完整签名却静默不做事。
4. 通用缺陷修在 `compat/` 或核心，并同步补最小行为回归与结构归属检查。
