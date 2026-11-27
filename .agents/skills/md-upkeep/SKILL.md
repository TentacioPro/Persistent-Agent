---
name: md-upkeep
description: Maintain Persistent Agent's Markdown filesystem after a verified task or when asked to trim, archive, or update project state. Preserve prior context and completed tasks, then append a verification entry.
---

# Markdown upkeep

1. Read `CONTEXT.md` under `## Now`, `TODO.md`, and the last 20 lines of `LOG.md`. Identify verified completions and retain every open item and blocker.
2. Check the live docs for private material before archiving. Mark completed TODO items as `- [x] ~~text~~ (YYYY-MM-DD, agent)`. Run `python scripts/md_upkeep.py trim --archive` before a trim. It makes a byte-identical pair in `archive/`, drops completed TODO groups, and keeps `## Now` plus an archive link. A group remains live while any subtask is open.
3. Refresh `## Now` with current behavior, the latest gate, and the next action. Keep it at 25 lines or fewer. Put durable decisions in the relevant spec before retiring them from live context.
4. Append verification with `python scripts/md_upkeep.py log --agent <harness> --spec <id> --did "<what changed>" --gate "<command and result>"`. For docs-only work, record the specific docs checks. Leave older log entries and archived files intact.
5. Review the staged diff and verify open items, archive links, and public-safe content. Commit or push when the task authorizes it. Report the archive paths and measured before/after sizes if a trim ran.
