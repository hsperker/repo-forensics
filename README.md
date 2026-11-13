# Repo Forensics

A portable assessment skill for Codex and Claude Code, grounded in Adam Tornhill's *Your Code as a Crime Scene*, second edition (2024). It combines reproducible Git evidence with an agent's investigation of code, architecture and context.

This package is an independent implementation. No endorsement by the author, publisher or CodeScene is claimed. The book is a methodological reference and is not included.

Start with [SKILL.md](SKILL.md). The [chapter map](references/book-techniques.md) covers Parts I–III, distinguishes implemented evidence from manual/deferred techniques, and cites the physical book's printed pages. The book is not included or needed at runtime.

## Use the same folder in either agent

Copy the **entire** `repo-forensics` directory, retaining scripts, config and references:

| Host | Project installation | Personal installation |
|---|---|---|
| Codex | `.agents/skills/repo-forensics/` | `~/.agents/skills/repo-forensics/` |
| Claude Code | `.claude/skills/repo-forensics/` | `~/.claude/skills/repo-forensics/` |

These paths follow [official Codex skill documentation](https://learn.chatgpt.com/docs/build-skills) and [official Claude Code skill documentation](https://code.claude.com/docs/en/skills), checked 2026-10-29. The package uses only common `name`/`description` frontmatter and relative resources. No hooks, dynamic prompt commands, MCP server or provider-specific substitutions are required. Installation writes a skill folder; the assessment itself reads the target repository. This delivery does not install anything into personal settings.

Invoke it by name in your agent, for example:

```text
Use the repo-forensics skill to assess this repository's maintenance
hotspots and architecture. Use 2025-10-29 through 2026-10-28 inclusive,
pin the current HEAD, keep social analysis disabled, and investigate at most
three useful candidates. Save the report and evidence outside the repository.
```

Claude Code also exposes `/repo-forensics`. Natural-language invocation avoids depending on host-specific command syntax. Start a fresh session if your host has not discovered a newly copied skill. Host loading was documented and the portable CLI tested; live end-to-end launches in both agent products were not performed.

## Run the evidence tool directly

Python 3.10+ and Git 2.43+ are required. No dependencies or installation commands:

```sh
python3 /path/to/repo-forensics/scripts/assess.py \
  --repo /path/to/repository --revision HEAD \
  --since 2025-10-29 --until 2026-10-29 \
  > /path/outside/repository/evidence.json
```

The UTC end is **exclusive**. JSON is deterministic for pinned inputs; no project code, hooks or build commands are executed. Configuration overrides are optional; use `--config /path/outside/repository/config.json`. See [metric definitions and configuration](references/metrics.md) before interpreting the output. Public evidence redacts raw social configuration identities.

The core reports revision activity, text shape, sampled trends, co-change support/rates/SOC and explicit component summaries. Contribution distributions require opt-in. The agent then inspects candidates and writes a short [report](references/reporting.md). No CodeScene Code Health, defect probability, effort, ROI, truck factor or productivity score is calculated.

## Verify and explore

```sh
python3 -B -m unittest discover -s /path/to/repo-forensics/tests -p 'test_*.py' -v
```

Tests create and remove temporary synthetic repositories. They intentionally write fixtures; assessment scripts do not write target repositories. The sample can be recreated with [the fixture builder](tests/make_example.py); see [example report](examples/report.md) and [validation record](VALIDATION.md).

The [next phases](references/next-phases.md) prioritize real-repository calibration, history fidelity and focused source/data adapters. Keep assessment outputs private where paths, commit SHAs or contribution patterns reveal sensitive information.


## License

The original code, skill instructions, reference notes and synthetic examples in this repository are licensed under the [MIT License](LICENSE).

Adam Tornhill's book and other cited third-party works retain their own rights and are not covered by this project's license. The book is not distributed with the project.
