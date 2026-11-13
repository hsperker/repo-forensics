# Repo Forensics

Decide where to investigate before you refactor.

Repo Forensics is an experimental skill for **Codex and Claude Code**. It uses Git history and source inspection to find maintenance hotspots and review architecture.

Scripts collect reproducible evidence. The agent inspects code and diffs, weighs alternative explanations, and writes a short report. Each finding includes evidence, confidence, a next step, and a way to check the result.

See the [example assessment](examples/report.md), built from a synthetic repository.

## What it examines

- **Hotspots:** files that change often, alongside their size and indentation trends.
- **Change dependencies:** files that repeatedly change in the same commit, with counts and supporting commit IDs.
- **Architecture:** how changes cross boundaries you define, including application and test code.
- **Contribution patterns:** optional commit-attribution summaries for onboarding and continuity questions.

The methods come from Adam Tornhill's *Your Code as a Crime Scene*, second edition (2024). The [chapter map](references/book-techniques.md) explains which techniques are automated, which need judgment, and which remain unimplemented.

## Install and use

Requires **Python 3.10+** and **Git 2.43+**. Uses only the Python standard library.

Clone or download this repository. Copy its entire contents into one of these directories:

| Agent | For one project | For all your projects |
|---|---|---|
| Codex | `.agents/skills/repo-forensics/` | `~/.agents/skills/repo-forensics/` |
| Claude Code | `.claude/skills/repo-forensics/` | `~/.claude/skills/repo-forensics/` |

Ask your agent:

```text
Use repo-forensics to assess this repository's maintenance hotspots and
architecture. Pin the current HEAD and use the past 12 months of history,
stating the exact dates. Investigate up to three useful candidates.
Keep social analysis off. Save the evidence and report outside the repository.
```

Claude Code also exposes `/repo-forensics`. Start a fresh session if the skill does not appear. See the official [Codex](https://learn.chatgpt.com/docs/build-skills) and [Claude Code](https://code.claude.com/docs/en/skills) setup instructions.

Assessment reads committed history and source. It leaves the repository unchanged and runs no project code, builds, or hooks. See [SKILL.md](SKILL.md) for the workflow.

## Run the evidence tool on its own

From the cloned skill directory:

```sh
python3 scripts/assess.py \
  --repo /path/to/repository --revision HEAD \
  --since 2025-11-13 --until 2026-11-13 \
  > /path/outside/repository/evidence.json
```

Choose dates that fit your question. The start is inclusive and the end exclusive, both at midnight UTC. Output records the pinned revision, settings, counts, and limitations.

Use `--config /path/to/config.json` for exclusions, component boundaries, or trend paths. See [metric definitions and configuration](references/metrics.md) before interpreting the numbers.

## Limits

Commit history is an incomplete record of development. Squashes, renames, shallow clones, and generated files can distort the results. File size and indentation are rough complexity proxies. A hotspot or coupled pair needs investigation before it becomes a refactoring recommendation.

Social analysis is off by default. When enabled, it reports historical commit attribution; it does not measure knowledge, productivity, or a bus factor. The tool does not calculate CodeScene Code Health, defect probabilities, or financial returns.

See the [validation record](VALIDATION.md) for completed checks and compatibility limits. Two user-reported applications are tracked in the [pilot register](references/pilot-calibration.md); independent evidence checks, maintainer review and live testing in both agents remain [follow-up work](references/next-phases.md).

Outputs can reveal private paths, commit IDs, and contribution patterns. Treat them with the same care as the repository.

## Run the tests

From the cloned skill directory:

```sh
python3 -B -m unittest discover -s tests -p 'test_*.py' -v
```

Tests create and remove temporary Git repositories. Recreate the example with the [fixture builder](tests/make_example.py).

## License and attribution

The original code, skill instructions, reference notes, and synthetic examples use the [MIT License](LICENSE).

This is an independent project. No endorsement by Adam Tornhill, the publisher, or CodeScene is claimed. The book and other cited works retain their own rights; they are not distributed with this project or covered by its license.
