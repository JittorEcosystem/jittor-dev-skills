# CPU PCH、CAS 共享缓存与 `JT_FAST_DEV` 安全性验收

修改 `src/codegen/jit_compiler.*`、`src/utils/cache_compile.*`、`python/jittor/build/compiler.py`
或 `JITTOR_SHARED_CACHE` / `JT_FAST_DEV` 相关逻辑时，必须核对以下 7 条缓存安全不变量：

1. **校验加载成功后再原子提交 `.key`**：从共享缓存取回 `.so`/`.cc`/`.d` 后，先通过 `load_jit_lib()`（`dlopen` + `dlsym`）再原子落盘本地 `.key`；若加载失败，立即清除本地半成品回退本地重编，并在本地编译加载成功后覆盖修复损坏的共享条目。
2. **阻止外部可变头文件污染共享缓存**：发布到共享缓存时要求 `.d` 存在并对全部依赖做 `realpath` 规范化；凡不在仓库根、`cache_path/gen`、系统头目录或编译器标准 `-I` 内的外部用户头文件一律跳过发布。
3. **`rewrite_op=0` 磁盘编辑一致**：磁盘源码未被覆盖时，PCH 兼容性判断与共享缓存键必须基于实际磁盘源码计算，不能覆盖用户手工编辑。
4. **同进程多线程临时名防碰撞**：临时文件须带进程内原子单调递增序号（`.tmp.<pid>.<seq>`）。
5. **独立 inode 原子拷贝**：跨 `JITTOR_HOME` 与共享缓存间使用原子字节拷贝 + `rename`，不用硬链接共享可变 inode。
6. **CPU PCH 标志卫生**：仅对 `g++` 启用 `.gch`，正确跳过空格分隔的 `-L`/`-l`，遇 `-include`/`-imacros`/`-x`/`-nostdinc`/`-E`/`-fsyntax-only` 自动禁用 PCH，拒绝首 `#include` 前的意外代码。
7. **跨目录 ABI 归一化与配置隔离**：`core_abi_fingerprint()` 归一化绝对路径以支持跨 `JITTOR_HOME` / worktree 复用；`JT_FAST_DEV=1`（省略 PTX）进入 `get_build_config()` 隔离缓存目录。

回归入口：`tests/codegen/test_jit_compile_cache_and_pch.py`（含负向测试：外部可变头文件、损坏共享 `.so` 自愈、`rewrite_op=0` 磁盘编辑）与 `tests/build/`。
