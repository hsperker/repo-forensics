# Investigate a measured pattern

Read only the lens needed for the question. Inspect source and representative diffs before turning a metric into a finding. Keep a separate record of what was measured, what the source shows, and what remains a hypothesis.

## Hotspots and shape trends (Part I)

1. Establish the actual entrypoints, public contracts, tests and callers. Pick an important upcoming change or recurring maintenance task. A large file is less informative than knowing what engineers need to understand to make that change.
2. Compare revisions with the file's current size, then inspect responsibility boundaries, nested decisions, names and domain concepts. Use the book's cohesion and abstraction principles to identify a bounded improvement. No AST-based cohesion or cognitive-complexity measure is bundled.
3. For a shortlisted path, add it to `trend_paths` and rerun against the same SHA/window. Compare nonblank lines with total, mean and maximum indentation. Total indentation can grow just because more similarly shaped code was added. A falling count may be a formatter, a deletion, or extraction into another file rather than an improvement.
4. Read change reasons and diffs around notable samples. Look for migrations, new domain requirements, formatting, code generation, healthy test maintenance and ongoing refactoring as alternative explanations.
5. Recommend one coherent slice only after identifying a concrete comprehension or change problem. Relate it to an upcoming or representative task, preserve its public contract and name the regression behavior to validate. If the boundary or shared policy is unclear, the next action is to investigate that question. An assessment proposes the slice; it does not implement it.

Sampling cannot establish what happened between snapshots. A stable mean cannot establish that complexity is stable at the method level. Comparing languages or format conventions using absolute indentation scores is particularly weak. If all active code is straightforward, say so; do not manufacture debt to fill the report.

## Change coupling, architecture and tests (Part II)

Begin with support counts and SOC, then inspect a few contributing commits. A pair with one shared initial import is weak evidence. Check the configured raw commit-width cap and how much evidence it removed. Repeat with a different reasonable cap when conclusions depend on the threshold.

Classify a proposed relationship using source and domain evidence:

| Explanation | Evidence to seek | Appropriate response |
|---|---|---|
| Expected implementation/test relationship | Tests assert the changed public behavior | Retain the relationship; check test quality separately. |
| Producer/consumer contract | A real API, schema, protocol or deployment change requires both updates | Examine compatibility/versioning and whether coordinated work is acceptable. |
| Duplicated behavior | Similar logic and matching edits across commits | Consider one shared domain abstraction if it preserves useful boundaries. |
| Leaking implementation detail | Tests/other modules depend on internal storage/layout/flags | Investigate an interface or test abstraction that hides the detail. |
| Unrelated bundled changes | Bulk formatting, dependency upgrades, release or squash aggregation | Adjust scope or mark the pair as inconclusive. |
| Rename/delete artifact | Old/new paths co-occur only during movement | Treat as an identity discontinuity, not a design dependency. |

Map intended components explicitly. Define which relationships should be local, which interface changes legitimately span groups, and which violate a documented design rule. `__unmapped__` is a coverage gap, not a coherent architecture component. Component events are deduplicated per commit, so a change to five application files and two tests counts once for each group. Use monthly component events for test/application comparisons; adjust for partial months and inspect the actual kinds of changes.

For pipes/filters, inspect whether stages share hidden state or representations. For layers, distinguish public contracts from access to internal details. For services, check whether release/version compatibility is intentional. Strong co-change alone cannot select a new boundary or justify a service extraction. Cross-repository and multi-commit work are absent from this tool.

For delivery questions, inspect CI definitions and test source without running them. Seek existing authorized CI evidence for slow/flaky tests, failure causes and blocked feedback. Test coupling is neither coverage nor failure frequency. Static coverage numbers alone do not prove that assertions protect useful behavior.

## Business impact and prioritization (Chapter 7)

Use business exposure and credible next-change demand to select worthwhile investigations. Git activity cannot measure working hours, review delay, incident costs or engineering capacity.

For a debt-interest estimate, request existing tracker data with agreed categories: feature work, planned maintenance and unplanned corrective work. State the observation period, affected team, observed unplanned-work fraction, comparison baseline and fully loaded cost for the **same** period. An assumption-based excess-cost scenario is:

`max(0, observed_fraction - baseline_fraction) * period_staffing_cost`

Fractions use [0,1], not percentage points as whole integers. Example: 0.30 minus 0.10 is 0.20. This arithmetic does not show that all the excess was caused by code quality. Validate category quality, causation, baseline suitability and confounders such as incidents or regulation. Show sensitivity to the baseline and attribution fraction. The book's population-level research does not supply a guaranteed local effect size.

Keep recurring interest separate from one-time remediation cost. For a proposed improvement, state the smallest intervention, implementation estimate from the team, expected mechanism, measurable outcome and review date. A payback scenario requires both a justified attributable saving per period and the one-time cost. Label assumptions and uncertainty; do not infer ROI from churn, LOC, or a proprietary score that was never run.

## Social context and contribution distribution (Part III)

Social analysis requires a legitimate continuity, onboarding or coordination question. Keep it disabled for a purely technical assessment. Agree with the requester on scope and audience; keep detailed output local and share the minimum useful aggregate. Avoid small-group disclosures where pseudonyms can be trivially identified. The tool's pseudonyms are labels, not anonymization or access control.

Check identity aliases, bot accounts, imported history, shared accounts, squash attribution, pair/mob work and missing review activity. Alias values are exact email matches and private configuration. A small recent window cannot establish lifetime knowledge. A long window can overstate familiarity with code that has since changed.

Commit counts support a statement such as “the included author-field history is concentrated.” They cannot establish who understands, owns, can replace, or is available to maintain the code. The book distinguishes added-line proportions from revision-share patterns; this tool implements only the latter. It does not calculate a truck factor or infer who has left the team.

For a continuity concern, ask maintainers who can independently diagnose and change the critical behavior, who reviews it, what operational knowledge is needed, and what documentation/tests support learning. Pair on a concrete maintenance task, document a domain boundary or runbook, and validate that another person can complete the task. These observations are stronger than a bus-factor guess.

For a coordination concern, ask where changes wait, which teams must agree and whether multiple responsibilities share one module. Validate with authorized team context and delivery records. Contributor count does not measure coordination cost or identify an engineer as a bottleneck. Address the system and workflow; do not rank people by commits or draw conclusions about ability, motivation, performance or personality.

To limit group-decision bias, collect individual observations before a meeting, record competing explanations, and ask what evidence would change the team's conclusion. Git cannot diagnose groupthink, morale or retention risk. Do not turn the book's psychology examples into automated labels for people.

## Confidence and stopping

Use high confidence for a directly reproduced count or inspected source relationship under well-understood coverage. Use lower confidence for causes that require missing business, runtime or organizational data. Distinguish confidence in measurement from confidence in interpretation.

Stop when additional metrics would not change the next decision. Report a short prioritized set, explicit unknowns and the next validation task. If needed data is absent, leave the conclusion open and name the precise source required. A clean, inconclusive or limited-history assessment is a valid result.

Before delivery, use the [reporting guide's final claim check](reporting.md#final-claim-check). Apply it to the decision-first summary as well as each finding, where a qualified observation can otherwise become an unsupported assurance or promised benefit.
