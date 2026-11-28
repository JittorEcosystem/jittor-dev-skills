# Repository rules

本仓库只维护跨仓可复用技能（v2：正交核心技能 + 按需 `references/`）、机读清单 `skills/manifest.json`、安装器与静态检查工具。不要复制 Jittor 核心、测试、模型、单仓支持矩阵或运行产物。

- 先同步目标分支，保留本地改动，记录基线提交；在本仓建 `task/<slug>` 分支向 `main` 提 PR。
- 保持技能体系正交克制：优先把细分子专题沉淀为已有领域技能下的 `references/*.md`，仅在出现独立高频任务域时新增顶层 `skills/<slug>/SKILL.md`。
- 每个顶层技能必须包含有效 `name`（与目录名一致）与 `description` frontmatter，并在 `README.md` 与 `skills/manifest.json` 同步登记。
- 每个 `skills/<slug>/references/*.md` 必须被所属 `SKILL.md` 显式链接且在 `skills/manifest.json` 声明，不保留孤儿参考文件。
- 技能命令从目标项目 checkout 根目录执行；**目标项目 `AGENTS.md` 优先于共享技能**。
- 主仓工具与文档使用 `2.0-refactor` 链接引用，历史证据使用固定提交链接；不得包含过期路径（`agent/manuals/`、`python/jittor/src/`、`doc/source/`、`README.cn.md`）或个人主目录/主机地址/凭据。
- 修改后执行：
  ```bash
  python3 tools/check_skills.py
  python3 -m unittest discover -s tests -v
  ```
  本地有主仓 checkout 时额外运行 `python3 tools/check_skills.py --jittor-root <path-to-jittor>` 交叉核验主仓链接。
- 验证结果和任务进度记录到 issue/PR，不新增日期报告、缓存或第二份支持矩阵。
