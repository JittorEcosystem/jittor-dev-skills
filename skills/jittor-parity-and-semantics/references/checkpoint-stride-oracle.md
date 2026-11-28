# Torch Checkpoint 的 Storage、Stride 与别名验证

修改 Torch checkpoint 读取或张量序列化转换时：

1. 在真实 PyTorch 环境中构造包含 `contiguous`、`transpose`、带 `offset` 的切片、共享 storage 别名与非连续布局的 fixture，将期望的 `dtype`、`shape`、`stride`、`offset`、数值与别名关系一并落盘（不只存 contiguous 数组）。
2. 分别由真实 PyTorch 与被测加载器读取，并依据原始 storage 与元数据**独立解释地址映射**（避免两侧共用同一有缺陷的转换函数）。
3. 核对每个元素值与共享写入语义，覆盖零大小张量、标量、复数与受支持的低精度类型。
4. dtype 窄化须符合明确接口合同，不允许默认丢弃 `float64` 或整数精度。
5. 对损坏元数据与不支持格式必须抛出明确异常，禁止用宽泛 `except` 静默跳过加载部分模型。
6. 大权重 fixture 放 `$JITTOR_LAB_ROOT`，回归测试使用最小可重建样本。
