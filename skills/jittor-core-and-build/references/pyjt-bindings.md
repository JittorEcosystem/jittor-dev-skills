# PyJT 绑定生成与对象生命周期验证

修改 `python/jittor/build/pyjt_compiler.py`、`src/bindings/pyjt/` 类型转换或公开绑定时核对：

1. 使用 [render_bindings.py](https://github.com/Jittor/jittor/blob/2.0-refactor/tools/build/render_bindings.py) 从指定源码生成绑定，先查 `--help` 并将输出写到 lab；实际运行产物必须从当前 `jittor.compiler.cache_path` 获取，不能用 `find | head` 或最近修改时间猜测。
2. 对比真实生成代码中的函数签名、默认值、重载分派、异常翻译和返回策略，再触发真实编译和调用。
3. 手写 `_PyObject_New` 分配路径**不会自动清零自定义字段**；逐个核对构造初始化、析构与部分失败时的清理。
4. 同时维护 Python 对象与底层 view 内存生命周期：覆盖父对象先释放、临时返回、循环引用、别名读写与重复销毁，不以“import 成功”替代验收。
5. 公开对象 `identity`、模块归属或序列化路径变化时同步校验全部调用方；生成器修复需覆盖多种签名类别。
6. 危险 crash 复现用 `tests/_helpers/child_process.py` 隔离，首次编译按隔离规则串行准备。
