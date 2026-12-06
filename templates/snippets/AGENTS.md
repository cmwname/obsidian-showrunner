## Showrunner

Run the following command from the project root at the start of a Showrunner task. Replace the script path when installing these instructions.

```sh
python "/path/to/obsidian-showrunner/scripts/sync.py" --codex --inject
```

The output names the vault's `Status.md` and shows an excerpt. Read `00 For agents.md` in that vault for the shared protocol. Then open the linked project hub and relevant task note to recover the current version, decisions and next step. If a link is missing from the excerpt, search `Status.md` and `Projects/` for the task.

Keep deliverables in this project. At a checkpoint, use the vault protocol to update the task, the line in `Status.md` and the monthly journal. Record actual owner decisions, including rejected options, with links to the files. Then run the same command without `--inject` to rebuild the kanban and health report.

Use the files and tools available in this session. Keep secret values and private account information out of vault notes. Report any checkpoint writes or syncs that fail so they can be recovered.
