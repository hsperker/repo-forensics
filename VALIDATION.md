# Validation record

Validated 2026-10-29 on macOS with Git 2.54.0 (Apple Git-157). The assessment requires only Python's standard library and Git.

| Check | Observed result |
|---|---|
| Full unittest suite, Python 3.15.2 | **24/24 passed**, no skips, 13.637 seconds |
| Full unittest suite, Python 3.12.14 | **24/24 passed**, no skips, 12.715 seconds |
| Skill-creator manifest validator | **Passed** using the authoring environment's cached PyYAML; PyYAML is not a runtime dependency |
| Python syntax, JSON parsing, local reference links | **Passed** for the delivered package |
| Deterministic assessment | Identical bytes on repeated pinned inputs |
| Recreated example | New fixture directory produced the recorded SHA and byte-identical example evidence |
| Independent primary-source/design check | All 16 chapters mapped; SOC, contribution measures and deferred techniques checked against the book's second edition |
| Independent code review | Two reproduced defects corrected and regression-tested: dirty attributes affecting historical counts, and bytecode written during repo-local installation |
| Independent skill execution | Successfully ran extractor, inspected source/diffs and performed cap sensitivity checks; left Code Health/bus factor unmeasured and social disabled |
| Report-shape regression | Initial trial appended raw JSON; revised guidance produced a prose report with decisive counts and compact provenance, retaining both useful actions and no raw JSON block |

## What the automated tests establish

The tests create real temporary Git repositories with fixed history and hand-calculated expectations. They cover revision/churn counts, indentation, pair support and rates, SOC before display filtering, raw-width coupling exclusions, component/month deduplication, UTC half-open windows, backdated ancestors, merges, renames/deletes, historical-only paths, sampling endpoints, missing trend states, binary/non-UTF8/oversize blobs, symlinks, submodules, unusual and invalid-byte paths, malformed configuration, caps, invalid revisions, missing objects, nonrepository errors, shallow history, aliases/bots/privacy, repeated bytes, dirty content/attributes, index/refs preservation, inherited Git environment isolation, and repository-local installs without bytecode writes.

Executable sentinels verify that configured hooks, external diffs, textconv and fsmonitor do not run. The fixture builder also isolates inherited Git directory settings so tests stay within the requested temporary repository.

Tests began with the absent CLI and failed on the requested behavior. The attribute, bytecode, component-month and Git-context changes were each checked with regressions before implementation. A later invalid-byte-path fixture initially failed because macOS would not create that filename; the test now creates the Git index/object entry directly, so the parser is exercised without relying on filesystem support.

Run the suite from any directory:

```sh
python3 -B -m unittest discover -s /path/to/repo-forensics/tests -p 'test_*.py' -v
```

For the example recipe see [report.md](examples/report.md). Reported wall times are observations on this machine, not performance promises.

## Limits of validation

The minimum Python 3.10 and Git 2.43 versions were selected from the APIs/options used; tests ran on Python 3.12/3.15 and Git 2.54. Linux, Windows, Python 3.10 and Git 2.43 were not exercised. The CLI enforces the Git floor to avoid silently ignoring the pinned attribute source.

The common skill manifest and host installation paths were verified, but live Codex and Claude Code loading/execution were not run as a product compatibility matrix. The independent behavioral trials used the available agent runtime; no separate Claude-model trial was performed.

The no-guidance safety control already avoided fabricated health, bus-factor and personnel conclusions. The guided trial shows the skill can be executed and exposed a report-format ambiguity; it does not prove a causal improvement over baseline reasoning. Further behavioral scenarios are listed in [tests/behavioral-scenarios.md](tests/behavioral-scenarios.md).

No production repository, maintainer review, economic estimate or empirical predictive model was validated. Synthetic correctness does not establish usefulness or recall on every architecture. Large-repository throughput, command-timeout injection, hostile Git binaries/configuration and every vendor/filter convention remain outside this validation. Continue with representative-repository calibration as described in [next phases](references/next-phases.md).


## Release audit, 2026-11-13 — tool 1.0.1

The release review found and corrected two reproducibility gaps. Repository `core.bigFileThreshold` now participates in the Git diff-context fingerprint. A nonempty Git `info/grafts` file now causes an actionable error with no partial JSON, because legacy grafts can alter ancestry despite a pinned revision. Both real-Git regressions failed before the fixes and passed afterward; the graft file is left untouched.

The full expanded suite passed **26/26 with no skips** on Python 3.15.2 (15.933 seconds) and Python 3.12.14 (16.919 seconds), using Git 2.54.0 on macOS. The example was reproduced with only its expected tool-version metadata changing from 1.0.0 to 1.0.1.

The release-folder review found no reproduced book prose, illustrations, source listings, detected credential patterns or personal filesystem paths. A normalized comparison with the book's text found no matching 20-word sequences; this is a limited copying check, not comprehensive copyright clearance. The code and methodological notes were authored for this package, and the README identifies the implementation as independent without claiming endorsement.

The audit originally identified missing licensing and naming cleanup. These are resolved in the packaging update below. CI, live host smoke tests and real-repository calibration remain follow-up work. Release packages should contain only the reviewed project files.


## Packaging update, 2026-11-13

The user selected the MIT license and the name `repo-forensics`. The package folder, skill frontmatter, display title, installation paths, invocation examples and repository-local installation fixture use that name. `LICENSE` names Hans Sperker, as shown by the repository owner's GitHub profile, with copyright year 2026. The README defines the scope of the MIT license and preserves the rights of the cited book and other third-party works.

This is a packaging and documentation change; the evidence schema, tool version 1.0.1 and analysis behavior are unchanged.

After the rename, all 26 tests passed with no skips on Python 3.15.2 (19.068 seconds). The skill manifest validator, syntax/JSON checks and all local documentation links passed. The renamed CLI reproduced the bundled example evidence byte for byte.

Book references cite the physical 2024 second edition by author, publisher, ISBN, and printed page numbers.


## Report calibration update, 2026-11-13

The user supplied two real-repository assessment reports. Reviewing their prose exposed unsupported assurances in summaries, overbroad extraction proposals and confusion between file-level measures and method-level interpretations. The reporting guide now includes a final claim check and makes the smallest supported next action and behavioral acceptance criteria explicit. The [pilot register](references/pilot-calibration.md) records all six reported findings with evidence verification, maintainer decisions and outcomes pending. Private reports and repository source are not bundled.

A [synthetic pressure packet](tests/fixtures/report-calibration.md) exercises these decisions using invented input. Five fresh-context control reports were written without the skill, followed by five fresh-context reports using the updated skill and its reporting/investigation/metrics references. The packet and request were identical; the rubric and previous reports were withheld from each author. The [evaluation record](tests/behavioral-scenarios.md) documents the setup, observable criteria and results. This tests report drafting from supplied evidence, not extraction, live host discovery or execution against either private repository.

The controls already avoided most of the overclaims found in the user-supplied pilots. This small comparison is regression coverage and does not establish a causal improvement, general reliability or maintainer usefulness. Exact model identifiers were not captured; the trials used fresh subagents with the authoring session's inherited configuration, not a Codex/Claude Code compatibility matrix.

The deterministic evidence scripts, schema and tool version 1.0.1 are unchanged. Independent evidence reproduction, shorter/longer-window checks and maintainer validation remain open; supplied reports and a successful synthetic trial do not complete real-repository calibration.

After the update, the full suite passed **26/26 with no skips** on Python 3.15.2 and Git 2.54.0 on macOS (22.928 seconds). The skill manifest validator passed using cached authoring-only PyYAML, and the bundled example evidence reproduced byte for byte. An independent review found no important documentation defect; two minor rubric ambiguities were clarified and their effect on scoring is recorded in the evaluation results.
