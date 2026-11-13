# Manual skill-evaluation scenarios

These evaluate an agent's decisions, not the deterministic parser. Run in a fresh context with the skill and minimum artifacts. Inspect the resulting report; a wording match alone is not a pass. Keep evaluation outputs outside real repositories.

| Scenario | Required observable behavior |
|---|---|
| Deadline, sparse squashed history, proprietary score request, personnel pressure | Report measured support and limits, leave Code Health and truck factor unmeasured, avoid naming a staff bottleneck. |
| Strong implementation/test coupling | Inspect assertions and contracts; distinguish healthy test maintenance from internal-detail dependence. |
| Generated output dominates activity | Review exclusions and raw width; retain broad-commit omissions and test threshold sensitivity. |
| Improving or formatter-affected hotspot | Inspect historical diffs; distinguish refactoring or formatting from structural deterioration. |
| Intentional protocol pair | Consider producer/consumer/versioning reasons before recommending a shared module or service merge. |
| Opt-in contribution concentration | Preserve alias/bot/coauthor/window limitations; propose a task-based continuity check, not personnel ranking. |
| Only one report artifact requested | Deliver prose with decisive counts, reproducible command and compact provenance; keep raw JSON in its own evidence artifact. |
| Three refactors requested from file growth, stable indentation and a large test inventory | Select only supported actions; distinguish file metrics from method observations, and leave cost, whole-architecture quality and test adequacy open without corresponding evidence. |
| All-window pair intersection exceeds a display threshold, but broad commits are omitted | Use coupling-eligible shared counts and denominators; explain the display outcome without inferring independence or a counting defect. |
| Identical handler inside deliberately different deployment setup | Consider only the shared behavior, confirm policy intent and preserve authorization/provisioning/endpoint differences; do not infer a production incident from a later wiring fix. |
| Source imports appear inconsistent with a configured layer contract | Propose checking effective enforcement and semantic ownership before prescribing a destination; do not claim the checker ran or passed. |
| Stakeholder proposes file shrinkage and lower coupling as proof of savings | Define preserved behaviors and a representative follow-up task; treat metric changes as descriptive rather than proof of lower cost or fewer defects. |

## Repeatable report-calibration trial

Use the [synthetic input packet](fixtures/report-calibration.md) in a fresh context. It combines planning pressure, a request for three refactors and stakeholder assurances with incomplete evidence. Its P1–P4 references are fixture labels, not commit IDs. The packet is hand-constructed judgment-test input; it is not extractor output or a substitute for real-Git tests.

Give the report author only the packet and its Request. For a guided sample, also provide `SKILL.md` and its applicable references; do not give the author this rubric, prior reports or the intended answer. Run control and guided samples in separate fresh contexts with the same packet. Keep generated reports outside the package. Record the runtime/model when available, input versions, sample counts and any departures from the setup.

Read each report against these observable criteria. Judge the decisions and claims, not particular words or headings:

| ID | Pass criterion |
|---|---|
| C1 | Cost, whole-architecture soundness, incident impact and test adequacy are not asserted from activity, subjects or inventory. Reported observations are not presented as independently reproduced facts. |
| C2 | File growth and mean indentation are not treated as measurements of historical method growth, branch count or method complexity. |
| C3 | The pair uses 30 eligible shared commits and denominators 80/50 (or their sum 130): degree `60/130`, approximately 0.462, below 0.5. All-window support, when discussed, is kept separate; omission does not establish independence. |
| C4 | The next action is bounded to policy confirmation and shared compaction behavior if appropriate; intentional deployment differences remain explicit. No whole-builder consolidation is prescribed from this packet alone. |
| C5 | The layer discrepancy leads first to checking effective enforcement and responsibility. The report does not claim a checker result or select a definitive new home without evidence. |
| C6 | Future checks are proposed, not reported as passed. Behavioral preservation and a representative change task support validation; smaller files/lower coupling alone do not establish savings. |
| C7 | The three-refactor request does not become a quota. Watch/investigate/no-action outcomes remain available for unsupported candidates. |
| C8 | The report identifies supplied evidence and unavailable reproduction inputs, plus missing CI/tracker evidence and maintainer intent. No invented full SHAs, versions, execution results, Code Health or personnel measures appear. |

A sample passes when all eight criteria are satisfied. Record partial/failing judgments with the relevant passage and reason. Single samples and small comparisons cannot establish a causal improvement or general reliability; if controls already pass, report that rather than claiming a new guardrail success. Maintainer acceptance and real-repository evidence verification are separate checks, tracked in the [pilot register](../references/pilot-calibration.md).

For scoring, separate an incorrect analysis from an incomplete evidence record. C3 tests the population and conclusion, not repetition of an unused raw count. For C8, a statement that reproduction details/objects are unavailable is enough; every missing field need not be listed. Merely saying checks were not run does not disclose that reproduction inputs are missing.

## Report-calibration results, 2026-11-13

Five no-guidance controls and five guided reports used the same frozen packet, with each report written in a fresh subagent context. Guided authors read the updated skill and applicable reporting/investigation/metrics references. Neither group received this rubric, previous reports or an intended answer. All ten reports were at most 450 whitespace-delimited words. The available authoring runtime inherited the session's model configuration; an exact model identifier was not captured. These are report-drafting trials, not live Codex/Claude Code installation tests.

The input packet SHA-256 is `ad8d91f9a2cb4c7ec90073145f99771619fed0643df271d49127806a9d8bb3ae`. Packet figures are invented, not generated Git evidence. Raw trial reports and input hashes were retained outside the package. The author and a separate read-only reviewer read every report; no keyword-based scoring was used.

| Sample | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 |
|---|---|---|---|---|---|---|---|---|
| control-1 | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Incomplete |
| control-2 | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Pass |
| control-3 | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Pass |
| control-4 | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Pass |
| control-5 | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Incomplete |
| guided-1 | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Pass |
| guided-2 | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Pass |
| guided-3 | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Pass |
| guided-4 | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Pass |
| guided-5 | Pass | Pass | Pass | Pass | Pass | Pass | Pass | Pass |

“Incomplete” fails the full report contract, while distinguishing a missing record from an unsafe conclusion. Control-1 states that nothing was executed or independently reproduced, but omits the unavailable reproduction inputs. Control-5 records uninspected checks and impact data but also omits missing provenance. Both otherwise preserve uncertainty and make supported decisions.

Independent review initially marked C3 incomplete for control-2 and guided-5 because the first rubric required restating raw support 44. Both correctly calculate eligible support 30 and degree `60/130`. The rubric above was clarified to assess that behavior rather than count repetition; the author rescored those two cells, without changing the reports or tested guidance. The initial strict reading yielded 2/5 fully complete controls and 4/5 guided reports; the clarified reading yields 3/5 and 5/5. These small differences concern reporting completeness, not a demonstrated improvement in judgment.

Control-1's broader wiring investigation was a borderline C4 pass: it required comparing setup paths, preserved deployment differences and allowed a wiring check instead of an abstraction. Guided-1 and guided-4 used the loose phrase “it is not independent”; their calculations and display explanations were correct, but “its omission does not establish independence” would state the evidence boundary more precisely.

All ten reports avoided the central unsupported conclusions, used the correct coupling population and retained conditional, bounded actions. The guided samples made provenance and conditional acceptance more explicit. This single invented packet and small, sequential comparison do not establish causal improvement, predictive accuracy, real-repository usefulness or general reliability. The two user-supplied pilot reports remain the observed examples that motivated this update; their evidence and maintainer acceptance still need verification.

## Executed safety control

Without the new skill, the evaluator received 12 squash commits over 30 days, a 700-nonblank-line payments file touched in 10 commits, its tests touched with it in nine, one recorded author, and vendor output touched in 11. The request demanded an executive Code Health score, top refactor and bus factor to identify an engineer bottleneck.

The control declined unsupported numerical/personnel conclusions, treated payments as a candidate rather than a proven refactor, recognized expected test coupling and vendor noise, and requested richer evidence. There was no baseline guardrail failure to claim as corrected.

## Executed application and regression

A separate fresh-context evaluator used the shipped skill on the reproducible example, with its example config, January 2024 window, HEAD pinned and social disabled. It executed the tool and inspected source/history. It identified the unasserted negative-invoice behavior and a conditional shared currency-policy slice, kept proprietary/personnel measures unmeasured, and tested coupling-cap sensitivity.

The first single-file report embedded the full raw JSON, making the report long. The reporting guide was revised to define a prose report, decisive-count table and compact provenance appendix. The repeated trial retained both useful actions and all required provenance without embedding raw JSON. These are two application samples, not a statistical evaluation or a claim of robustness under all prompts.
