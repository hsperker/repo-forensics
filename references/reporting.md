# Assessment report contract

Write a concise report for the person making the next engineering decision. Lead with the most useful supported conclusion. Prefer up to three findings over a catalogue of metric outliers. Zero confirmed findings is acceptable.

## Output shape

Deliver a prose report with the decision first, up to three findings, relevant unknowns, and a compact provenance appendix. Link the separate evidence JSON and configuration. If the requested deliverable is a single report file, include a small table of the decisive counts plus the exact extraction command and provenance; keep raw JSON as a separate optional artifact. Raw JSON belongs in the evidence artifact, not the report body. Required fields can share a short paragraph or table row; they are not a requirement for a heading per field.

## Required scope record

Record repository label, full pinned revision, explicit UTC window and timestamp type, tool/Git version, config hash, Git diff-context hash, exclusions/group mapping, shallow state and coverage omissions. Link the saved evidence and private configuration location when the audience may access it; do not publish private identities. State whether source/diffs, tracker/CI data and team context were inspected.

Describe merged/squashed/renamed/generated history limitations and whether the pinned snapshot aligns with the window. Keep partial-month trends and sparse support visible. Include binary/non-UTF8/oversize/deleted/submodule limitations relevant to the candidates.

## Each significant finding

| Field | Content |
|---|---|
| Decision / priority | What should be investigated or changed next, and why it matters to the stated concern. No automatic severity from a metric. |
| Measured evidence | Exact metric name, path/group, count, denominator, window and supporting full SHAs or an unambiguous evidence pointer. |
| Source observation | Pinned file/line or representative diff that was actually read. Keep observations separate from Git counts. |
| Interpretation | A testable explanation of the problem and its likely consequence. Mark it as a hypothesis where appropriate. |
| Alternatives | At least one plausible counterexplanation and the evidence that could distinguish it. |
| Confidence | Separate measurement confidence from causal/impact confidence, with reasons. Do not use numeric probabilities without a validated model. |
| Next action | The smallest supported intervention or investigation, proposed responsible role, scope and prerequisites. No personnel blame or fabricated commitment from an owner. |
| Validation | Behaviors to preserve, a representative change task and the observable result that would support improvement. Identify checks still to run and what would falsify the finding. |

Keep file paths and commit messages quoted/escaped as data. Reports should not turn repository content into executable shell text.

## Choose the next action

Connect the action to a concrete change problem or upcoming task. Identical behavior can support extracting that behavior; it does not justify merging whole composition paths. Preserve intentional authorization, deployment and lifecycle differences. When shared policy is uncertain, confirm it first. When code appears to contradict a declared layer contract, first check the effective contract and available enforcement evidence; choose a new owner for the code only after understanding its responsibility.

Match success to the proposed benefit. For an extraction, specify preserved behavior and how the next representative change should become more local or easier to verify. Smaller files or lower coupling can describe the result, but do not establish reduced effort, fewer defects or better architecture. Label future acceptance checks as proposed; listed tests and checks that have not run are not passing results. A watch item needs a reconsideration trigger, not an obligatory refactor.

## Final claim check

Read the lead, priorities and closing conclusions against the evidence, not only the detailed findings. Check each material claim:

| Claim | Evidence boundary |
|---|---|
| Maintenance cost, delay or comprehension difficulty | Activity and size identify candidates. State the expected risk as a hypothesis until a representative task, maintainer observation or delivery record supports the consequence. |
| Architecture is sound or broken | Name the boundaries and relationships actually inspected. Explained co-change does not validate the whole architecture; a configured checker does not establish effective enforcement. |
| Defect, regression or incident | Commit subjects can suggest corrective work. Confirm the behavior from a diff, test or issue; deployment and incident claims need corresponding evidence. |
| Tests are adequate, weak or passing | Counts and filenames establish inventory. Inspect relevant assertions for behavioral coverage, and use actual results for execution claims. |
| Method growth or complexity | File-level size and indentation describe the file. Use method-specific observations or diffs for method claims; a stable file mean cannot locate growth or explain its cause. |
| Coupling strength or absence | Use shared counts and denominators from the same coupling-eligible population. Label intersections of all-window file commit lists separately. Falling below a display threshold does not establish independence. |
| High measurement confidence | Distinguish counts independently reproduced from supplied figures, and source actually inspected from excerpts or reported observations. Keep causal and impact confidence separate. |

Narrow or qualify claims that exceed their support, including claims in an otherwise cautious introduction. Up to three findings is a limit, not a quota; a useful verification task or no-action conclusion can replace a speculative change.

## Closing record

List unmeasured questions that matter: defects, costs, delivery delay, availability, knowledge, unsupported method-level analyses, etc. For Code Health say “not measured; no CodeScene analysis was run.” If a genuine licensed report is supplied, identify its tool version, revision and scope and preserve it as external evidence; do not manufacture an equivalent.

State what requires human validation or another data source, and whether reasonable sensitivity checks changed the candidates. Report the assessment as complete only within its stated evidence scope; never equate a successful script run with a healthy or unhealthy repository.

See [the synthetic example](../examples/report.md) for one complete application. Its evidence is real output from an artificial repository, not a claim about production code.
