# Downloads organizer for Windows

Showrunner can move finished downloads into an archive by extension and date, for example `PNG/2026-12-18/screenshot.png`. An optional Obsidian note reports the latest batch. If you connect a file name prefix with a project, matching downloads land in `Projects/<Project>/<Type>/<YYYY-MM-DD>` inside the archive, and the report links the files and any matching project note.

The date is the later of file creation and last write in local time. A file completed on December 18 stays under `2026-12-18` even if the task runs days later. Files from the same day share a folder within each type. Updating the checkout leaves existing archives and undo journals intact. No settings change is needed.

The organizer runs locally with Windows and Python 3.12 or later. Task Scheduler keeps it running after Codex, Claude Code and Obsidian close. Keep the checkout in a stable location while the task is installed.

## Set up with Codex or Claude Code

Open the Showrunner checkout and paste this prompt. In Claude Code you can also use `/showrunner:downloads`.

> Set up Showrunner Downloads using `docs/downloads.md`. Ask me these questions in order and use any answers I already gave you.
>
> 1. When should sorting happen? Default to the next day, at the first available Windows run. If I prefer the evening of the same day, ask for a local time.
> 2. Which folder should receive new downloads, and which folder should hold the organized files? Ask for both paths.
> 3. Optional: Should Showrunner show the results in Obsidian? Offer the existing Showrunner vault if configured and confirm the vault location.
>
> Save my settings under `%LOCALAPPDATA%/Showrunner/Downloads/settings.json`. Preview the moves and show which files are eligible before the initial apply or schedule installation. If I ask to attach files to projects, use explicit filename prefixes I confirm. Keep settings, reports and journals local. Give me the path to the report if I enabled one.

## Set up manually

Create `%LOCALAPPDATA%/Showrunner/Downloads/settings.json` with your own paths. `vault` and `projects` are optional. Set `mode` to `same_day` and add a local `time` such as `20:00` for an evening run.

```json
{
  "source": "C:/Example/Incoming",
  "destination": "D:/Example/Archive",
  "mode": "next_day",
  "vault": "D:/Example/Vault",
  "projects": { "cover_": "Cover Art" }
}
```

From the Showrunner checkout, use PowerShell:

```powershell
python .\scripts\downloads.py
python .\scripts\downloads.py --apply
.\scripts\install_downloads.ps1 -Python (Get-Command pythonw.exe).Source
```

The first command only previews. The scheduled job runs at midnight and at sign-in in `next_day` mode, with catch-up after a missed run. A file is eligible when its creation and last write timestamps both fall before today. An evening run also accepts today's files. The archive keeps both copies when two names collide. Files still downloading, system entries and existing folders stay at the source. Set your browser or downloader to save new files in the chosen source folder.

## Open the report or undo a batch

Open **Downloads → Latest** in Obsidian. The report lists counts by extension. Only files matched by an explicit project prefix appear by name with a local file link. When several prefixes match, the longest wins. The report stays local and may contain private file links, so keep that note out of publicly synced vaults.

The organizer prints the journal path after a move. Logs and journals live under the settings directory in `runs/`. Use `python .\scripts\downloads.py --undo <journal-path>` to restore that batch. The undo checks the saved contents and refuses to replace a file with the same original name. To stop the schedule, unregister `Showrunner Downloads` in Windows Task Scheduler.
