# What you can use Persistent Agent for

| Use case | Available path |
| --- | --- |
| Project and personal planning | Set a goal, let the watcher draft a next step, and review it in the terminal inbox. |
| Writing and review | Draft a portfolio outline, checklist, study plan, or status update. Correct a reply to teach a reusable preference you can approve. |
| Personal memory | Pick up a recent conversation and reuse approved preferences. The local SQLite database keeps the full records. |
| Daily brief and weekly planning | The managed Slack edition includes playbooks and recurring schedules. The terminal edition can draft a brief from information you supply. |
| Delegation | The managed Slack edition defines async researcher, reviewer, and conversation-clone subagents. [Upstream architecture](architecture.md) |
| Local orchestrator | [Spec 001](../specs/001-role-routing/SPEC.md) proposes bounded tasks, model settings per role, run receipts, and restartable delegation. |
| Second brain | The proposed vault workflow captures sources with provenance, retrieves notes with citations, and presents proposed writes for review. Current memory is useful for preferences and goals. |

## How the orchestrator could work

Give the coordinator an outcome such as “prepare a decision brief from these notes.” It sets the finish line and hands bounded work to a lead researcher. The lead can split the task among allowed workers. A reviewer checks the brief against the supplied sources, and the coordinator returns the reviewed artifact with any unresolved points.

Each role can carry its own model, endpoint, context size, output cap, timeout, and fallback. On the tested laptop, Qwen is the coordinator and reviewer candidate because it kept the approved lesson across turns. Gemma is a faster drafting candidate. Liquid is suitable for short classification experiments. They can run sequentially on one local GPU. The [measured model list](personal.md) has the results and switching commands.

## How the second brain could work

Start with an explicitly chosen Markdown vault or folder of project notes. Capture the source and date, index the content, answer with links to the supporting passages, and put proposed note updates in a review queue. Record decisions, open questions, and follow-ups as separate notes you can inspect. Store private material locally, including excerpts and indexes.
