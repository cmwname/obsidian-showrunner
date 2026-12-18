# Changelog

## 0.5.0 — 2026-12-18

- Group new downloads by local completion date within each file type, including project folders. Preview and Obsidian links show the dated paths. Existing archives and undo journals remain usable.

## 0.4.0 — 2026-12-09

- Add an optional Windows downloads organizer with preview, next-day scheduling, undo, project prefix rules and an Obsidian summary.
- Document the portable Markdown workflow for AI assistants and update the project icon.

## 0.3.0 — 2026-12-07

- Codex can open the same vault with a read-only status command and rebuild its kanban and health report at a checkpoint.
- Add Codex setup instructions and an AGENTS.md snippet that use the shared Showrunner protocol.
- Respect the Claude Code configuration directory when locating global setup and transcripts.

## 0.2.0 — 2026-11-01

- English only: the `lang` option and the Russian templates are gone. Service names (`Status.md`, `Projects/`, `System/`, `Templates/`) are fixed; note content can be in any language.
- `health.active_statuses`: tell the health check which `status` values count as active, so you can keep your own vocabulary.
- Project hubs are recognised by layout (`Projects/<P>/<P>.md`), not by a `type` value.

## 0.1.0 — 2026-11-01

First public version.

- Status board injected at session start; mirror sync after every answer.
- Mirror of agents, skills, `CLAUDE.md` rules, auto-memory and session history into `System/`.
- Session notes with masked secrets; past months folded into `Sessions/YYYY-MM/`.
- Skills: `showrunner` (read/write protocol), `setup` (`/showrunner:setup`).
- Vault templates and `CLAUDE.md` / agent snippets.
- Kanban view `System/Board.md`, generated from the status board (Obsidian Kanban plugin format).
- Health report `System/Health.md`: stuck tasks, broken links, missing fields and summaries, active tasks off the board; issue count injected at session start.
- Folded summary callout at the top of every hub and task note.
- Status board injected on any SessionStart hook event, not only with `--inject`.
- Demo vault of a fictional studio, 17 unit tests.

Board, summary and health check were adopted after trying the vault against obsidian-second-brain's conventions.
