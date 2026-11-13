# Method map and book reference

Primary methodological source: Adam Tornhill, *Your Code as a Crime Scene*, second edition, The Pragmatic Bookshelf, 2024. ISBN-13: 979-8-88865-032-5.

All locators below refer to **printed page numbers in the physical book**. This is an original implementation map, not a replacement for the book. Book prose, illustrations, examples, and source listings are not distributed. Platform documentation informs installation; the book supplies the assessment methodology.

Status: **Automated** = bundled script produces a defined measure; **Partial** = script supplies evidence for a manual investigation; **Manual** = documented reasoning using source/context; **Deferred** = no bundled implementation; **External** = additional data or a specialized tool is required. A manual workflow is not a tested automated detector.

## Part I: understanding and technical debt

| Chapter / printed locator | Technique | Implementation and boundary |
|---|---|---|
| 1, pp.3–9 | Understandability; inherent domain difficulty versus avoidable design difficulty; metric limitations | **Manual:** inspect responsibilities and change tasks. No universal complexity score. |
| 2, pp.14–19 | Use historical patterns to narrow the search; probabilistic hotspots | **Partial:** file revision counts plus size; investigate candidates, do not label them defects. |
| 3, pp.21–30 | Change frequencies, size, active minority, debt prioritization | **Automated:** revisions, line churn, pinned text size. **Adaptation:** nonblank physical lines include comments; the book's cloc code-only LOC does not. Rank by revisions then size; no invented risk formula. |
| 4, pp.33–45 | Hierarchical hotspot views, language-neutral scope, relevant period, defects and action | **Automated:** explicit dates, paths, component labels. **Manual:** compare groups and select a useful period. **Deferred:** enclosure/tree-map visualization and cumulative activity plots. **External:** verified issue-to-defect links; commit words alone are insufficient. |
| 5, pp.49–60 | Logical indentation, total/mean/SD/max, historical curves; distinguish growth, worsening structure, stability and improvement | **Automated:** size/indentation summaries and optional evenly sampled change snapshots. **Partial:** interpret curves and diffs. **Adaptation:** sample cap is explicit; full trajectory is not inferred. Formatting/language shifts break comparisons; flat code can remain difficult. |
| 6, pp.65–79 | Cohesion, LCOM4, nesting/bumpy structure, meaningful names, domain types, encapsulation | **Manual:** inspect a hotspot's responsibilities, concepts and callers. **Deferred:** AST-based LCOM4, nested-block/bumpy-road detection, smell detection and cognitive-complexity parsers. Indentation is not a substitute for these measures. |
| 7, pp.83–98 | Debt consequences, uncertain delivery, unplanned work, ongoing interest versus remediation cost | **Manual/External:** collect tracker categories, delays, business exposure, costs and baseline; document an assumption-based business case. No ROI, time-to-fix multiplier or defect cost is derived from Git. Procedure in investigation.md. |

## Part II: architecture and delivery

| Chapter / printed locator | Technique | Implementation and boundary |
|---|---|---|
| 8, pp.109–113 | Same-change temporal coupling; expected tests, duplication, producer/consumer relationships and misplaced responsibility | **Automated:** pair support, symmetric degree, conditional co-change rates, SHAs. **Manual:** read source/diffs to classify expected versus incidental dependencies; no automatic merge/split recommendation. |
| 9, pp.118–132 | Sum of coupling, centrality, combine hotspots/coupling, modernization and architectural decay | **Automated:** SOC counts repeated partner occurrences before display thresholds; component grouping deduplicates files per commit. **Partial:** compare intended boundaries and architecture significance. **Deferred:** rename continuity, ticket/time logical changes, weighted-recency algorithms. Repeat with comparable inputs to evaluate an intervention. |
| 10, pp.141–157 | Assess pipes/filters, layers and services; group by architectural meaning; recover design principles | **Automated:** explicit named path groups, unmatched group, overlap errors, component activity/coupling. **Manual:** identify allowed dependencies, inspect interface versus implementation changes. **Deferred:** cross-repository ticket grouping and logical changes spanning days/weeks (pp.155–156); static dependency extraction. |
| 11, pp.163–177 | Production/test coupling and revision trends; brittle test abstractions, duplication, assertions and safety nets | **Partial:** file coupling plus deduplicated monthly component activity can compare application and tests. **Manual:** inspect fixture/schema dependencies, behavior assertions, runtime costs, coverage and failure history. Strong test coupling can be healthy. **External:** CI timing/failure/coverage feeds; coverage is not test effectiveness. No automated test-smell verdict or delivery-bottleneck score. |

## Part III: organization and future work

| Chapter / printed locator | Technique | Implementation and boundary |
|---|---|---|
| 12, pp.183–194 | Group dynamics, silence and decision biases; commit vocabulary as context | **Manual:** collect independent observations before discussion, ask open questions, challenge a favored explanation. **Deferred:** commit-word clouds; sentiment and psychological diagnoses are not supported. Do not infer groupthink from Git. |
| 13, pp.203–211 | Contributor counts around hotspots, communication dependencies, Conway alignment, team maps | **Automated, opt-in:** distinct author-field identities and commit shares, explicit aliases and bot patterns. **Partial:** ask whether cross-boundary work needs coordination. **Deferred/External:** author-to-team history, communication networks, team interactions and actual coordination delay. |
| 14, pp.217–233 | Low cohesion and organizational friction; knowledge concentration and truck-factor heuristics | **Manual:** combine inspected responsibilities with scoped contribution patterns and team validation. **Deferred:** truck/bus-factor estimation and added-line main-developer measures (pp.229–230). Concentration does not establish exclusive knowledge or blame. |
| 15, pp.235–252 | Added-line knowledge maps; revision-share patterns and fractal views; onboarding/offboarding; misuse limits | **Automated, opt-in:** commit-revision shares corresponding to the entity-effort perspective (pp.241–243). **Manual:** validate maintainers, reviewers and learning plans. **Deferred:** added-line maps, remaining-line blame, fractal visualization, availability/attrition modeling. No numerical fragmentation formula is attributed to the book. |
| 16, pp.255–265 | Non-code/IaC, function hotspots/coupling, developer graphs, pair/mob credit, IDE reading, runtime context, AI/low-code comprehension | **Partial:** tracked UTF-8 artifacts can reuse file activity/coupling. **Manual:** check readability and serialized-file limitations. **Deferred:** method/function identity and history, network traversal, coauthor-trailer allocation, IDE reading/edit sequences, runtime profiling, automatic AI-readability gates and platform-specific low-code semantics. |

## Faithful concepts, explicit adaptations

- Count co-change occurrences, retain support, and investigate causes. Directional conditional rates are an implementation addition for interpretation; they reveal neither edit order nor causal direction.
- SOC sums shared-commit edge weights, including pairs below display thresholds. Broad-commit exclusions change its scope and are disclosed.
- A single reachable revision replaces the book's demonstration with all refs; unrelated branches are excluded. Merge commits are omitted; their reachable non-merge ancestors remain. Merge-only edits are therefore absent from activity.
- Time windows use committer dates and UTC half-open boundaries for reproducibility. There is no automatic lifetime claim or claim that a one-year window suits every repository.
- The tool does not reproduce Code Maat or CodeScene output byte for byte. In particular it does not calculate CodeScene proprietary Code Health, classify red code, reproduce research results on the assessed repository, or borrow population-level effect sizes as local measurements.
- Social shares count one recorded author per commit. Historical added lines, commit counts, current ownership and knowledge are different quantities. Pairing, reviews and informal learning are unobserved.
