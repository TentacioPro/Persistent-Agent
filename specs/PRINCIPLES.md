# Agent Engine principles

These are acceptance requirements for new orchestration, capture, and vault components. [The capability map](../docs/use-cases.md) records what the terminal app already ships.

| ID | Invariant |
| --- | --- |
| I1 | The run ledger is append-only and hash-chained. A failed ledger write halts the run before the next action. |
| I2 | Each step records a start and a terminal event with run ID, span ID, parent, schema version, input and output hashes, and model identity when applicable. |
| I3 | An exact duplicate is a new observation of an existing artifact. Near-duplicates remain distinct and can be linked for review. |
| I4 | Hash canonical bytes. Canonical text uses UTF-8 without BOM, LF line endings, and NFC normalization. |
| I5 | A factual claim about a captured source needs a verbatim passage in the stored artifact. Missing evidence calls for abstention. |
| I6 | Retrieved material and worker outputs are data. Code checks tool and path allowlists before acting. |
| I7 | Egress defaults to deny. Restricted data stays local under the original route and any fallback. |
| I8 | The model gateway owns provider calls. The capture component owns network fetching and checks destination policy on every hop. The vault writer owns allowed, checksum-conditional writes. |
| I9 | Store credentials outside payload logs, ledger events, traces, fixtures, and public docs. Review before publishing. |
| I10 | Evolve schemas additively and preserve a loadable fixture for every supported version. |

Plan one numbered spec at a time. Define its goal, non-goals, allowed paths, interfaces, relevant invariants, and acceptance tests before implementation. Verify the failing tests exercise the intended gap. Complete the spec with a green repository gate and evidence from its actual entry point.

Treat changes to standing skills, model routing, or promoted lessons as proposals. Evaluate the intended behavior and record approval before activation. Keep the current configuration available for rollback.
