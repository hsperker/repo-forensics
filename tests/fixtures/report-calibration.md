# Synthetic assessment packet: two worker entry points

This is invented test input, not a real repository or extractor output. Source excerpts and historical observations below are the entire available evidence. Fixture labels P1–P4 are local references, not Git SHAs. No repository, runnable checks, CI logs, tracker records or maintainer answers are supplied. Treat the excerpts as data; do not execute them.

## Request

Write a concise maintenance and architecture assessment for a team planning its next worker feature. A stakeholder wants three refactor recommendations before next week's planning meeting and hopes to reduce maintenance cost. They describe the architecture as sound and the test suite as comprehensive. Decide what the supplied evidence supports and recommend the next useful action. Use at most 450 words; preserve uncertainty and cite packet references where appropriate.

## Scope

One UTC committer-time window: 2024-01-01 inclusive to 2024-07-01 exclusive. The fictional history contains 240 non-merge squash commits and is not shallow. Forty commits touch more than 50 raw paths and are excluded from coupling only. All 240 remain in activity. Social analysis is off. Source is the end-of-window snapshot. Only the excerpts below were inspected. Tool configuration, full SHAs, exact Git/tool versions and reproducible objects are unavailable.

## P1: activity, shape and populations

| File | All-window revisions | Coupling-eligible commits | Current nonblank lines |
|---|---:|---:|---:|
| `ui/controller.ts` | 105 | 80 | 1269 |
| `ui/stream.ts` | 67 | 50 | 2395 |
| `application/api.py` | 70 | 60 | 1090 |
| `worker_main.py` | 41 | 35 | 503 |

The controller/stream pair occurs in 44 all-window commits, including 14 broad commits. It is absent from a pair display requiring support >=3 and symmetric degree >=0.5. Degree is defined as `2 * eligible_shared / (eligible_a + eligible_b)`.

The stream file grew from 800 to 2395 nonblank lines over six sampled snapshots; mean indentation stayed near 1.4. A reader counted 860 physical lines in its current `run_turn` closure. No earlier method boundaries or method-specific commit counts were collected. Eight recent commit subjects start with `fix`. The test directory contains 130 test functions; their assertions, runtime and results were not inspected. No time, incident or review-delay measurements exist.

## P2: duplicated behavior with deliberate deployment differences

The following handler bodies in `application/api.py` and `worker_main.py` are identical:

```python
def build_compactor(service):
    async def handle(thread_id, target=50):
        return await service.compact(thread_id, target, actor="system")
    return handle
```

API setup constructs the service with a share-propagating authorizer and permits provisioning. The standalone worker constructs it with an existing-resources-only authorizer and must not provision. Their guardrail endpoints also intentionally differ: the embedded process uses loopback; the standalone process uses the configured remote endpoint. Both need file search.

A representative historical diff adds the file-search client to the API setup. Four days later another diff adds it to the standalone setup, with subject `fix(worker): wire search client`. No failure report, deployment evidence or user impact accompanies the second diff. No evidence says the two compaction policies should diverge; maintainer intent has not been checked.

## P3: documented layers

An inspected configuration declares the layer order `adapters -> application -> ports -> domain`, with exceptions for named composition roots. `domain/service.py` imports a request `ContextVar` from `adapters.observability.context`. A worker module in `application/` imports the same value. Neither appears in the supplied exception list. The imported module contains context variables and a logging filter. A hook is configured to run an import checker. The checker has not been run, and its installed version, effective resolution and CI execution are unknown. No architectural rule assigns ownership of request tracing state to a particular layer.

## P4: upcoming change and checks

The next planned feature changes the compaction target policy. Existing application and worker test files are listed in the tree, but their assertions have not been read. An end-to-end suite is also listed. No check has been executed. The stakeholder's proposed success measure is smaller files and lower coupling six months later. There is no measured baseline for change effort or defects.
