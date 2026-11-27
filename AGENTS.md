# Working on Persistent Agent

1. Read `CONTEXT.md` under `## Now`, `TODO.md`, and the last 20 lines of `LOG.md`.
2. For a feature or runtime change, read [Agent Engine principles](specs/PRINCIPLES.md) and the active spec in [the index](specs/INDEX.md). Scope one spec at a time with allowed paths, named acceptance tests, and a verification command. Confirm the acceptance tests expose the gap before implementation.
3. Verify the changed entry point. The repository gate is `uv run ruff check .`, `uv run ruff format --check .`, and `uv run python -m unittest discover -s tests`. For a real model claim, record the model, configuration, task, and observed result.
4. After verification or when asked to update the Markdown filesystem, run [md-upkeep](.agents/skills/md-upkeep/SKILL.md). Append evidence to `LOG.md` and keep the live context and queue short.

The repository and its archives are public. Keep user conversations, learned preferences, private sources, traces, weights, and credentials in local storage. Publish only the branch and artifacts authorized for the task.
