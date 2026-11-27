# CONTEXT

## Now

- Personal mode supports terminal chat, SQLite goal drafts, and reviewed lessons. It uses one local model at a time.
- Qwen3 4B is the default for the complete workflow. Gemma and Liquid are selectable, with measured trade-offs in [personal mode](docs/personal.md).
- The [use case map](docs/use-cases.md) distinguishes the terminal workflow, managed Slack features, and proposed work.
- [Spec 001](specs/001-role-routing/SPEC.md) is a draft for a coordinator, per-role model profiles, and verifiable worker runs. The implementation starts with a scoped spec and red acceptance tests.
- Private runtime state belongs in `.personal-agent/`. Specs and verification summaries use synthetic examples.

## Archive

- [Previous copy](archive/CONTEXT-20261127-102212-800313.md)
