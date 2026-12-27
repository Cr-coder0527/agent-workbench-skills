# Agent Workbench Skills

Three independent, portable [Agent Skills](https://agentskills.io/specification) for everyday programming and open-source collaboration. English instructions, bilingual quick start, no API keys or paid services required.

## Skills / 技能

| Skill | Use it for / 用途 |
|---|---|
| [github-issue-triage](skills/github-issue-triage/SKILL.md) | Turn an issue into a bounded implementation and verification plan. / 查重、判断认领状态、提炼验收项和测试计划。 |
| [test-evidence-review](skills/test-evidence-review/SKILL.md) | Inspect test logs without mistaking skipped, broken or unrun tests for passing tests. / 分析测试记录，区分通过、未运行、环境阻塞与真实失败。 |
| [c-code-tutor](skills/c-code-tutor/SKILL.md) | Explain beginner C code line by line and trace edge cases. / 逐行讲解 C 语言程序、内存和边界问题。 |

## Quick start / 快速开始

Copy the desired complete folder from `skills/` into your agent client's skill directory, or open its `SKILL.md` and ask a compatible agent to use it. Installation paths vary by client; see its documentation. Skills work independently and do not modify system settings.

将 `skills/` 下需要的完整技能文件夹复制到兼容客户端的技能目录，也可以直接让智能体阅读相应的 `SKILL.md` 并使用。具体安装路径请以客户端文档为准。技能彼此独立，不修改系统配置。

Example prompts / 示例：

- “Use github-issue-triage to analyze this issue and propose acceptance tests. Do not post anything.”
- “Use test-evidence-review to compare these baseline and candidate logs.”
- “用 c-code-tutor 逐行解释这段 C 代码，并给出一个反例和修复方案。”

### Test evidence CLI / 测试证据工具

Python 3.9+ (standard library only). The CLI accepts local pytest, Rust or unittest logs. It reports recognized summary counts and exit codes without claiming unobserved tests passed. The included examples are fictional.

```sh
python3 skills/test-evidence-review/scripts/review_logs.py \
  --baseline examples/baseline-pytest.txt --candidate examples/candidate-pytest.txt \
  --baseline-exit 1 --candidate-exit 0
python3 -m unittest discover -s tests -v
python3 scripts/validate_skills.py
```

The CLI never runs tests itself and never reads credentials, sends data, or contacts external services. A passing parsed summary is evidence about that supplied log, not proof of correctness. Logs with no recognized summary remain unknown.

该工具只分析本地日志，不主动运行测试、不访问网络、不读取凭据。日志解析结果仅代表现有证据，并不保证程序正确。无法识别的日志不会被误判为通过。

## Contribution / 贡献

Keep examples fictional; add regression tests for parser changes; keep skill folders independently usable. Before posting comments, claiming issues, or sending pull requests, explicitly confirm the user's intended external action and respect repository contribution rules.

请使用虚构测试示例；修改解析器时补充回归测试；保持各技能可单独使用。涉及认领、评论、提交 PR 等公开操作时应尊重用户授权和项目贡献规则。

[MIT License](LICENSE)
