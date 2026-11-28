# 真实多卡 Ascend HCCL 验收与同步策略证明

当前 `hccl_collective_begin/end()` 在默认 `full` 模式下保留前后设备/流同步，`stream-order` 依赖 `aclstream` 顺序。
`JT_HCCL_COLLECTIVE_SYNC` 在进程内首次读取后缓存，A/B 必须使用独立进程；默认值修改须经完整多卡验收，不能凭主机桩测试或单次模型运行翻转。
前置环境见[Ascend 910B 指南](https://github.com/Jittor/jittor/blob/2.0-refactor/docs/guides/hardware/ascend-910b.md)。

## 1. 多卡任务准备与准入用例
- 至少 2 张已分配 Ascend 卡，记录型号、驱动、固件、CANN 与源码 SHA；优先用 `jittor.distributed.launch --backend hccl`（当前拒绝多机 HCCL，不把单机验收外推多机）。
- 首次编译串行准备；各任务隔离缓存与 `rootinfo` 文件，外部传 `ASCEND_RT_VISIBLE_DEVICES`，不硬编码卡号。
- 先跑设备准入用例（`JITTOR_HCCL_STATUS_TEST_MODE=npu` 在缺设备时显式失败而非 skip）：

```bash
export JITTOR_TORCH_SHIM=0
export JITTOR_HCCL_STATUS_TEST_MODE=npu
for mode in full stream-order; do
  JT_HCCL_COLLECTIVE_SYNC="$mode" \
    python -m jittor.distributed.launch --backend hccl --nproc-per-node "$NPROC" \
    --log-dir "$RUN_DIR/$mode" --timeout 120 \
    -- python -m pytest -q \
    tests/backends/comm/hccl/test_hccl_backend_status.py::test_hccl_status_on_declared_runtime
done
```

## 2. 四算子数值、竞态与负向路径
- 补齐 `all_reduce`、`all_gather`、`broadcast`、`reduce` 设备用例：用 rank 和迭代号构造独立参考（不以 `full` 作为唯一真值）；`reduce` 按当前公开契约只验 root 输出（不移植非 root 清零假设）；HCCL 当前无同目录 `reduce_scatter`。
- 输入由设备前序算子产出、输出由设备后续算子消费，避免每轮读回同步掉竞态；跨多种大小跑 ≥200 轮并独立重跑，全程开 `forbid_backend_fallbacks()`。
- 初始化负向测试隔离运行，覆盖缺 rank/rootinfo、无效 rank、写入失败与 peer 超时，要求整个任务非零退出。

## 3. 证明同步策略与收益
- 用 CANN profiling 实际调用/timeline 证明 `full` 与 `stream-order` 同步差异，再同口径比较端到端耗时（同流不必然重叠）。
- `broadcast` root 分支目前另有 `aclrtMemcpy` 与 `aclrtSynchronizeDevice()`，不受 begin/end 开关控制；改动该处须单独证明生命周期、时序与数值。结果写入 GitHub issue/PR，注明未覆盖范围。
