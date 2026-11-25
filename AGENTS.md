# Repository rules

本仓库只维护跨仓可复用技能、通用参考模板和技能静态检查工具。不要复制 Jittor 核心、测试、模型、单仓支持矩阵或运行产物。

- 先同步目标分支，保留本地改动，记录基线提交；在本仓建 `task/<slug>` 分支向 `main` 提 PR。
- 每个技能位于 `skills/<slug>/SKILL.md`，包含有效的 `name`（与目录名一致）与 `description` frontmatter；`README.md` 必须列全且仅列真实存在的技能。
- `skills/<slug>/references/*.md` 必须被所属 `SKILL.md` 显式链接，不保留孤儿参考文件。
- 技能命令从目标项目 checkout 根目录执行；**目标项目 `AGENTS.md` 优先于共享技能**。
- 主仓工具与文档使用 `2.0-refactor` 链接引用，历史证据使用固定提交链接；不得包含过期路径（`agent/manuals/`、`python/jittor/src/`、`doc/source/`、`README.cn.md`）或个人主目录/主机地址/凭据。
- 修改后执行 `python3 tools/check_skills.py`（本地有主仓 checkout 时一并运行 `python3 tools/check_skills.py --jittor-root <path-to-jittor>` 交叉核验主仓链接）。
- 验证结果和任务进度记录到 issue/PR，不新增日期报告、缓存或第二份支持矩阵。
