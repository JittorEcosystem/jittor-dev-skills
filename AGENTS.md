# Repository rules

本仓库只维护可复用技能和必要的技能检查工具。不要复制 Jittor 核心、测试、模型或运行产物。

- 先同步目标分支，保留本地改动，记录基线提交。
- 每个技能包含 `name`、`description` frontmatter；README 必须列全技能。
- 技能命令从目标项目 checkout 执行；项目规则以目标项目的 AGENTS.md 为准。
- 主仓工具使用链接引用，历史证据使用固定提交链接；不要将旧结果当作当前验收。
- 修改后执行 `python3 tools/check_skills.py`，并核对受影响命令在目标源码中的路径和参数。
- 验证结果和任务进度记录到 issue/PR，不新增日期报告、缓存或第二份支持矩阵。
