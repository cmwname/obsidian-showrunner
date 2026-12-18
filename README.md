<p align="center"><img src=".claude-plugin/icon.png" width="128" alt="Showrunner icon"></p>

<h1 align="center">Obsidian Showrunner</h1>

<p align="center"><b>A shared Obsidian workflow for AI assistants.</b></p>

Keep your project context in one Obsidian vault. Each session starts with the status board and the relevant task note. At the end, record what changed, what you decided, and what to do next. Another assistant can pick up the same task from those notes.

The workflow uses plain Markdown. Give an assistant access to the vault or share the relevant notes in chat. Assistants with write access can update the notes directly. Claude Code has a plugin with automatic hooks, and Codex has a setup guide and commands for reading status and rebuilding vault views.

## What you get

- **A status board Claude loads on its own.** `Status.md`: waiting for you, in progress, interrupted, next. A hook injects it at session start, so Claude knows where things stand before you type.
- **A kanban that maintains itself.** The status board is rebuilt as a kanban (`System/Board.md`) on every sync. One source of truth, two views, zero extra writes.
- **Decisions, including the rejected ones.** Each task note has *Now*, *Versions* and *Decisions*. "v04 rejected: too close to the reference" stays on record, so nobody proposes it again.
- **A summary on top of every note.** A folded two-line callout says what the note is and where it stands. Agents read it and skip notes that don't matter; you see the content first.
- **A health check that runs itself.** `System/Health.md` lists stuck tasks, broken links, missing fields and active tasks that fell off the board. Claude sees the count at session start and cleans up once a week.
- **A protocol for multi-agent writes.** The main session owns the status board and the decisions. Subagents append one line to a monthly journal. No collisions, no five agents rewriting the same note.
- **A live mirror of your setup.** Your agents and their prompts, skills, every `CLAUDE.md`, Claude's auto-memory: all browsable in Obsidian, rebuilt after every answer. You can finally see how your team is wired.
- **Session history you can read.** Each session becomes a note with your prompts in order, the projects it touched and the agents it called. Past months fold into one folder each. Tokens and API keys are masked.
- **Cheap on tokens.** Agents read the board, then Grep and open only the section they need. The vault is never dumped into context.
- **Works with Obsidian closed.** The vault is plain files on disk. If you run the Obsidian MCP server (Local REST API), agents also get heading-level reads and frontmatter queries.

## How it works

```mermaid
flowchart LR
  subgraph Claude Code
    P[Main session<br/>producer] -->|brief + task note path| A[Subagents]
  end
  P -->|status, versions, decisions| V[(Obsidian vault)]
  A -->|one journal line| V
  H[[SessionStart / Stop hook]] -->|mirror: agents, skills,<br/>rules, memory, sessions| V
  V -->|status board injected<br/>at session start| P
```

| Part | What it is |
|---|---|
| `skills/showrunner` | The read/write protocol: when to update what, how to read cheaply |
| `skills/setup` | `/showrunner:setup`: finds your vault, writes the config, scaffolds notes, wires `CLAUDE.md` and agents |
| `hooks/hooks.json` | Runs the sync at session start (and injects the board) and after every answer |
| `scripts/sync.py` | The mirror. Python standard library only, writes a file only when it changed, ~0.15 s on a warm cache |
| `scripts/downloads.py` | Optional Windows downloads organizer with a vault summary and local undo journal |
| `templates/` | Vault skeleton, `CLAUDE.md` and agent snippets |

## Install for Claude Code

```text
/plugin marketplace add cmwname/obsidian-showrunner
/plugin install showrunner@showrunner
/showrunner:setup
```

Setup asks which vault to use (it reads Obsidian's vault list), which folders are separate projects, and whether to move an existing `STATUS.md` or `backlog.md` into the vault.

**Requirements:** Claude Code, Python 3.8+, bash (on Windows it comes with Git for Windows, which Claude Code already needs). Obsidian, with the Local REST API plugin for MCP access, is optional.

## Use with Codex

Codex uses the same Markdown notes with instructions in your project's `AGENTS.md`. This workflow requires Python 3.8+ and access to the project and vault on disk.

1. Clone or download Showrunner. If this project already uses Showrunner with Claude Code, reuse its vault and `.claude/showrunner.json`. To start fresh, copy the contents of [`templates/vault/`](templates/vault) into a new vault folder, then create `.codex/showrunner.json` in your project with `{"vault": "/path/to/vault"}`. Keep your local config out of public commits if it contains private paths.
2. Merge the [Showrunner snippet](templates/snippets/AGENTS.md) into your project's `AGENTS.md` and replace the script path with the actual path to Showrunner. Start a Codex session in that project.
3. Check the connection from the project root:

   ```sh
   python "/path/to/obsidian-showrunner/scripts/sync.py" --codex --inject
   ```

   This prints a bounded excerpt of `Status.md` and leaves the vault untouched. At a checkpoint, Codex updates the task, status board and journal. It then runs the same command without `--inject` to rebuild `System/Board.md` and `System/Health.md`. Claude Code can pick up the handoff from those same project notes.

`.codex/showrunner.json` takes precedence in Codex mode. Relative vault paths are based on the project root. Use `--project` when running from another directory, or `--vault` to select a vault explicitly. `inject_limit` caps the excerpt, and `board` and `health` control the generated views.

## Use with other AI assistants

Copy the [vault templates](templates/vault) into your Obsidian vault. Share `00 For agents.md`, `Status.md` and the relevant task note with your assistant. Ask it to resume from the recorded next step and to update the status and decisions at a checkpoint. You can apply the proposed edits yourself when the assistant only has access through chat.

## Organize downloads on Windows

The optional [downloads organizer](docs/downloads.md) moves completed files by extension and local completion date (for example, `PNG/2026-12-18/`), defaults to next-day sorting and can write a summary to `Downloads/Latest.md` in your Showrunner vault. It runs on its own schedule and works with the Codex setup prompt or the `/showrunner:downloads` skill in Claude Code.

## Try the demo

[`examples/demo-vault`](examples/demo-vault) is the vault of a made-up cycling channel with three agents. Open it in Obsidian and start from `00 Home.md`. `System/` in it was generated from [`examples/demo`](examples/demo) by `python tools/build_demo.py`. Look at `System/Sessions/2026-10/` for the monthly folding and the masked token.

## Configuration

`.claude/showrunner.json` in your project. Without it the hooks do nothing, so the plugin is safe to install globally.

```json
{
  "vault": "~/Obsidian/team",
  "projects": { "channel": "Channel", "bot/": "Upload bot" },
  "rules": { "max_depth": 3, "exclude": ["vendor"] },
  "mirror": { "agents": true, "skills": true, "rules": true, "memory": true, "sessions": true },
  "inject_status": true,
  "inject_limit": 4000,
  "board": true,
  "health": { "stale_days": 7, "active_statuses": ["in progress", "waiting for owner"] }
}
```

| Key | Meaning |
|---|---|
| `vault` | Vault folder, absolute, `~/…` or relative to the project |
| `projects` | Folder or path substring → project hub name. Sessions that touched it link to the hub |
| `rules` | Where to look for `CLAUDE.md` files and which folders to skip |
| `mirror` | Turn parts of the mirror off |
| `inject_status`, `inject_limit` | Load the status board at session start, capped at N characters |
| `board` | Build the kanban view; `false` turns it off |
| `health` | `stale_days`: when an active task counts as stuck. `active_statuses`: which `status` values count as active, so you can keep your own vocabulary. `false` turns the check off |

## Privacy

- The vault holds your prompts. Keep it private; don't push it to a public repo.
- Masking is pattern-based: Telegram and AWS tokens, `sk-`/`ghp_`-style keys, JWTs, `password=…`, and any 40+ character blob outside a URL. It catches the common cases, not all of them. Setup greps the first sync for leftovers.
- Paths in generated notes are shown as `~/…` and `./…`, so your username doesn't end up in the vault.
- The sync script runs locally without network calls or telemetry. Files read by an AI client are subject to that client's data settings.

## Compared to other Obsidian + Claude tools

There are good projects in this space. Showrunner is narrower: it doesn't try to be your second brain. It runs one team on one project and makes that team visible.

| | Showrunner | Second-brain kits ([obsidian-second-brain](https://github.com/eugeniughelbur/obsidian-second-brain), [obsidian-mind](https://github.com/breferrari/obsidian-mind)) | Session exporters ([agent-sessions-export](https://github.com/alexivanovvv/agent-sessions-export), [Claude Code Sync](https://community.obsidian.md/plugins/claude-code-sync)) |
|---|---|---|---|
| Focus | the agent team's status and decisions | your whole knowledge base | transcripts as notes |
| Status board loaded at session start | yes | partly (dashboards, context injection) | no |
| Kanban | generated from the status board | maintained by hand alongside status, daily and logs | no |
| Vault health check | every sync, count shown at session start | on demand (`/obsidian-health`, broader) | no |
| Rejected options as a first-class record | yes | ADR-style decisions | no |
| Who-writes-what rules for subagents | yes | not described | no |
| Mirror of agents, skills, rules, memory | yes | no | no |
| Session history with masking, folded by month | yes | partly | yes, that's their job (masking varies) |
| Footprint | 2 skills, 1 script, no dependencies | dozens of commands, Node or extra tools | one script or Obsidian plugin |

Based on their READMEs in November 2026. Corrections welcome.

## Limitations

- Automatic hooks and mirroring agents, skills, rules, memory and transcripts are Claude Code features. Codex uses explicit commands and the shared vault notes. Browser-only chat clients require a separate way to pass files in and apply edits.
- One project per vault is the tested setup. Several projects can share a vault if their hubs don't clash.
- The transcript format is not a public API; if Claude Code changes it, the session mirror may need an update.

## License

MIT
