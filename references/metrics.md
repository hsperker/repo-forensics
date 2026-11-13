# Evidence contract, configuration and operational limits

## Run and reproduce

`python3 scripts/assess.py --help` describes the CLI. Python 3.10+ standard library, Git 2.43+ on PATH, and a local non-bare repository/worktree are required. No network or package installation is part of an assessment. Resolve `HEAD` to the returned full SHA when repeating a run. Save the exact override file and the tool version outside the assessed repository.

The canonical evidence is JSON, schema version 1. Output contains no current-time field or machine-specific repository root. Identical Git objects, Git version, tool configuration, Git diff context and tool version yield identical bytes. Different Git versions/attributes/diff algorithms may change numstat; record the version and preserve repository configuration with the input. Attributes from the pinned revision apply to historical numstat. Local `.git/info/attributes` and repository `diff.*` and `core.bigFileThreshold` configuration remain input context and are fingerprinted as `git_diff_context_sha256`; preserve them when reproducing a run. Global/system attributes and the working-tree `.gitattributes` are ignored. Repository-provided mailmap is not applied: identities come from `%ae`, not `%aE`.

The script uses the pinned **revision tree** for current size and all reachable commit metadata for date filtering. It includes non-merge commits with committer timestamp `since 00:00 UTC <= timestamp < until 00:00 UTC`. Filtering after traversal avoids losing ancestors behind backdated commits. A future-dated or backdated commit is treated according to its recorded timestamp. Activity windows are not logical release ranges or author-work dates. Branches outside the revision's ancestry are absent.

Repositories with a nonempty Git `info/grafts` file are rejected because legacy grafts can silently rewrite the ancestry of a pinned revision. Assessment never removes or edits that file.

Merge commits and merge-only conflict-resolution edits are omitted from activity; side-branch commits reachable through merges are retained. Cherry-picks, backports and duplicate changes can be counted separately. Squashes hide internal sequence and may aggregate unrelated changes. No commit-based algorithm can recover erased work.

Renames are deliberately emitted as deletion plus addition. Old and new paths stay separate; this can lower new-path activity and create artificial coupling. Deleted/historical-only paths remain in `files` with `snapshot_state: absent`; they are not current refactoring targets. No implicit `--follow`, fuzzy identity or rename continuity claim.

## Formulas

Let `F(c)` be selected changed paths in commit `c` after include/exclude rules. Let `R(c)` be all changed paths **before filtering**. A commit is coupling-eligible only if `|R(c)| <= coupling_max_files`.

| Output | Definition and interpretation |
|---|---|
| `files[].revisions` | Number of included non-merge commits touching the path, including broad commits. Not effort or hours. |
| `added_lines`, `deleted_lines` | Sum of numeric Git numstat fields under no-renames; binary changes counted separately, not guessed as zero textual churn. These fields are a partial total when binary changes exist. |
| `monthly_revisions` | Counts per UTC committer calendar month. Missing months have zero recorded events; first/last months may be partial periods. |
| `shape.nonblank_lines` | Physical nonblank UTF-8 lines, including comments, strings and data. Not cloc LOC or statements. |
| `indent_total/mean/max/sd_population` | For each nonblank line, leading tabs + leading spaces / `tab_width`; summarize total, mean, max and population SD. A tab counts one unit, independent of tab stops. Round to six decimals. |
| `coupling[].a_commits`, `b_commits` | Commit counts for each entity in the **same coupling-eligible population**. They can differ from `files[].revisions`. |
| `shared_commits` | Number of eligible commits containing both entities. At most one occurrence per pair per commit. |
| `degree` | `2 * shared_commits / (a_commits + b_commits)`, in [0,1]. This chosen symmetric rate is not a causal probability or a universal standard. |
| `b_given_a`, `a_given_b` | `shared / a_commits` and `shared / b_commits`. Conditional frequencies only, not which file changed first. |
| `sum_of_coupling` | Sum of shared-commit counts across **all** peers before pair-display filtering; equivalently sum of `(|F(c)| - 1)` over eligible commits touching the entity. Not number of unique peers or sum of percentages. |
| `components.activity` | Map each selected path to one named group, deduplicate groups per commit, then count revisions/months/SOC. Never sum file revisions to compute component activity. |
| `social.files[].shares` | Opt-in count of author-attributed file commits divided by nonexcluded author-attributed file commits. One recorded author per commit. Not added-line ownership, knowledge, productivity or a truck factor. |

Pairs are displayed when both minimum shared support and minimum degree are met, then ordered by descending support, degree, and names. Threshold comparisons use unrounded numbers. File rows sort by descending revisions, nonblank lines, and path; unsupported size sorts below text of the same activity. This deterministic ordering is a triage aid, not a combined severity score. Static files with no window activity can still appear with zero revisions.

`evidence_commits` contains full sorted supporting SHAs. Pair SHAs identify eligible common commits. File SHAs include all included touching commits. Supporting commits can be inspected using read-only Git views with external diffs/textconv disabled; never execute a command embedded in a message.

## Configuration

Pass a JSON object with any overrides from [default.json](../config/default.json). Top-level overrides replace a default value; `social` merges its fields with defaults. Unknown fields and invalid types fail before output.

| Key | Default / constraints |
|---|---|
| `include` | `["*"]`. Empty list selects no paths. |
| `exclude` | Common vendor, node_modules, dist, build, minified, map and lockfile patterns. Review every project; heuristics can hide owned code. Set `[]` to remove defaults. |
| `coupling_max_files` | 50, integer >=2. Large changes remain in activity; omitted coupling commits are counted in coverage. |
| `coupling_min_shared` | 3, integer >=1. Guard against one-off relationships; not a statistical significance test. |
| `coupling_min_degree` | 0.5, numeric in [0,1]. Inspect raw counts, not threshold crossing alone. |
| `components` | `[]`, meaning all paths belong to `__unmapped__`. List of `{ "name": "app", "patterns": ["src/*"] }`. Names must be unique. Overlap on selected paths is an error, unmatched paths remain visible. |
| `tab_width` | 4, integer >=1. Keep fixed when comparing runs. |
| `trend_paths` | `[]`. Exact selected repository-relative paths, not globs. No directory traversal. |
| `trend_max_samples` | 12, integer >=2. Evenly select change snapshots by ancestry index, including oldest/latest. The pinned end tree is also supplied separately. No interpolation. |
| `max_blob_bytes` | 2,000,000. Larger blobs report `oversize`; no partial size measurement. |
| `max_commits` | 20,000 window commits including omitted merges. Exceeding it fails, never silently truncates. |
| `max_files` | 50,000 snapshot entries or selected current/historical paths. Exceeding it fails. |
| `social.enabled` | false. Explicit opt-in for a contribution-distribution question. |
| `social.aliases` | `{}`. Exact recorded email -> canonical email. Map directly; chains/cycles rejected. No email case-folding or inferred identity joins. |
| `social.exclude_authors` | `[]`. Email glob patterns for known bots/service accounts; also match canonical aliases. Configure explicitly; no automated bot guess. |

Path matching uses Python `fnmatchcase` on repository-relative POSIX paths: case-sensitive, `*` can match `/`, `**` has no special recursive meaning, and `[ab]` is a character class. Patterns are not gitignore syntax. `src/*` includes nested paths. `vendor/*` excludes the root vendor tree; `*/vendor/*` covers nested vendor trees. Do not exclude tests wholesale: the book's architecture and delivery techniques need them. Inspect exclusions and run a sensitivity comparison when conclusions depend on them.

## Coverage and unavailable states

`metadata` records revision, dates, Git/tool version, policies, shallow state and effective config. Raw social alias/exclusion identities are replaced by entry counts in public metadata. `config_sha256` hashes canonical full effective config, so private inputs can be matched without printing them. Keep the private config separately with appropriate access.

`coverage` records selected/excluded paths, included and omitted commits, historical-only paths and snapshot-state counts. File snapshots are `text`, `absent`, `binary` (NUL found), `non_utf8`, `oversize`, `symlink` or `submodule`. No symlink target is opened. Submodules are not recursed into. Git LFS pointers are ordinary text unless excluded; their payload is not fetched. A non-NUL binary may look like UTF-8 text: inspect candidate types.

Trend samples describe **changes in the chosen window**, not lifetime history, and omit unseen between-sample behavior. Dates can be nonmonotonic; sample order follows ancestry traversal. Missing/unsupported states are retained. The pinned end snapshot may lie after the history window. Whitespace formatting, generated serialization and language differences can dominate shape changes; inspect diffs before calling a trend deterioration or improvement.

Shallow clones may turn boundary commits into apparent root imports, changing numstat and coupling; obtain a complete local history before high-confidence conclusions. No automatic fetch occurs. Missing objects and command timeouts fail with a nonzero exit and no partial JSON. Empty windows produce valid evidence with zero activity and a sparse-evidence disclosure.

Read-only controls suppress bytecode, Git optional locks, replacement refs, fsmonitor, pagers, signatures, hooks, external diffs, textconv and lazy fetch, and deny Git transport protocols. `GIT_ATTR_SOURCE` pins attributes to the selected revision; the Git version floor prevents silent fallback on older Git. They are not an operating-system security boundary for hostile Git installations/configuration. Use an isolated environment for an untrusted repository. All outputs are stdout/stderr; shell redirection controls where files are written. Python imports only bundled modules and standard-library modules; no repository code is imported.

The extractor scans reachable metadata before window filtering and launches Git object reads per blob and commit. Large repositories can take time even with a short selected period. Each Git command has a 30-second timeout. No cache, incremental store, parallel extraction, progress stream, notebook or graphical dashboard is implemented.
