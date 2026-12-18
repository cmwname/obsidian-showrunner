"""Exercise the Windows organizer with a synthetic archive and vault."""

import json
import os
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import downloads


@unittest.skipUnless(os.name == "nt" and sys.version_info >= (3, 12), "Windows and Python 3.12 required")
class DownloadsTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.source, self.archive, self.vault, self.state = [root / name for name in ("in", "out", "vault", "state")]
        for folder in (self.source, self.archive, self.vault, self.state):
            folder.mkdir()
        self.day = date.today().isoformat()
        self.tomorrow = date.today() + timedelta(days=1)

    def test_extensions(self):
        for filename, expected in (("a.Jfif", "JPEG"), ("README.md", "Markdown"), ("a.pdf", "PDF"),
                                   ("a.projects", "Other"), ("a", "No Extension")):
            self.assertEqual(downloads.category(filename), expected)

    def test_next_day_and_evening(self):
        (self.source / "today.jpeg").touch()
        (self.source / "waiting.crdownload").touch()
        (self.source / "folder").mkdir()
        self.assertEqual(downloads.plan(self.source, self.archive, "next_day", {}, date.today()), ([], 1))
        entries, waiting = downloads.plan(self.source, self.archive, "next_day", {}, self.tomorrow)
        self.assertEqual((len(entries), waiting), (1, 0))
        self.assertEqual(entries[0]["source"], "today.jpeg")
        self.assertEqual(len(downloads.plan(self.source, self.archive, "same_day", {}, date.today())[0]), 1)

    def test_date_is_local_completion_day_even_when_run_later(self):
        from datetime import datetime, time

        (self.source / "first.png").touch()
        second = self.source / "second.png"
        second.touch()
        stamp = datetime.combine(self.tomorrow, time(12)).timestamp()
        os.utime(second, (stamp, stamp))
        entries, _ = downloads.plan(self.source, self.archive, "next_day", {}, self.tomorrow + timedelta(days=2))
        self.assertEqual([e["folders"] for e in entries], [["PNG", self.day], ["PNG", self.tomorrow.isoformat()]])
        self.assertFalse(list(self.archive.iterdir()))

    def test_project_prefix_and_collision(self):
        (self.source / "art_cover_v2.pdf").touch()
        folder = self.archive / "Projects" / "Cover" / "PDF" / self.day
        folder.mkdir(parents=True)
        (folder / "art_cover_v2.pdf").touch()
        rules = {"art_": "Artwork", "art_cover_": "Cover"}
        entries, _ = downloads.plan(self.source, self.archive, "next_day", rules, self.tomorrow)
        self.assertEqual(entries[0]["folders"], ["Projects", "Cover", "PDF", self.day])
        self.assertEqual(entries[0]["target"], "art_cover_v2 (2).pdf")
        self.assertTrue((self.source / "art_cover_v2.pdf").exists())

    def test_moves_and_undo_preserve_windows_stream(self):
        source = self.source / "reference.jpg"
        source.write_bytes(b"image")
        Path(f"{source}:Zone.Identifier").write_bytes(b"[ZoneTransfer]\r\nZoneId=3\r\n")
        entries, _ = downloads.plan(self.source, self.archive, "next_day", {}, self.tomorrow)
        completed, failures = downloads.apply(self.source, self.archive, entries, self.state)
        self.assertEqual((len(completed), failures), (1, 0))
        target = self.archive / "JPEG" / self.day / source.name
        self.assertFalse(source.exists())
        self.assertEqual(target.read_bytes(), b"image")
        self.assertIn(b"ZoneId=3", Path(f"{target}:Zone.Identifier").read_bytes())
        journal = next(self.state.glob("run-*.jsonl"))
        self.assertEqual(downloads.undo(self.source, self.archive, journal), 0)
        self.assertEqual(source.read_bytes(), b"image")
        self.assertFalse(target.exists())

    def test_changed_destination_is_kept_on_undo(self):
        (self.source / "reference.pdf").write_bytes(b"before")
        entries, _ = downloads.plan(self.source, self.archive, "next_day", {}, self.tomorrow)
        downloads.apply(self.source, self.archive, entries, self.state)
        target = self.archive / "PDF" / self.day / "reference.pdf"
        target.write_bytes(b"after")
        self.assertEqual(downloads.undo(self.source, self.archive, next(self.state.glob("run-*.jsonl"))), 1)
        self.assertEqual(target.read_bytes(), b"after")
        self.assertFalse((self.source / target.name).exists())
        self.assertFalse(list(target.parent.glob(".showrunner-*.tmp")))

    def test_report_lists_only_explicitly_project_linked_assets(self):
        folder = self.vault / "Projects" / "Cover Art"
        folder.mkdir(parents=True)
        (folder / "Cover Art.md").touch()
        entries = [
            {"folders": ["Projects", "Cover Art", "JPEG", self.day], "target": "cover_[copy] (2).jpg"},
            {"folders": ["PDF", self.day], "target": "unlinked-name.pdf"},
        ]
        downloads.write_report(self.vault, self.archive, entries, 0, 1)
        target = self.vault / "Downloads" / "Latest.md"
        text = target.read_text(encoding="utf-8")
        self.assertIn("Moved: 2", text)
        self.assertIn("Waiting until the next day: 1", text)
        self.assertIn("../Projects/Cover%20Art/Cover%20Art.md", text)
        self.assertIn("- PDF: 1", text)
        self.assertIn("- JPEG: 1", text)
        self.assertIn(f"/JPEG/{self.day}/cover_%5Bcopy%5D%20%282%29.jpg", text)
        self.assertNotIn("unlinked-name", text)
        downloads.write_report(self.vault, self.archive, [], 0, 0)
        self.assertEqual(target.read_text(encoding="utf-8"), text)

    def test_report_preserves_existing_user_note(self):
        folder = self.vault / "Downloads"
        folder.mkdir()
        target = folder / "Latest.md"
        target.write_text("# My original note", encoding="utf-8")
        with self.assertRaises(ValueError):
            downloads.write_report(self.vault, self.archive, [], 1, 0)
        self.assertEqual(target.read_text(encoding="utf-8"), "# My original note")

    def test_configuration_rejects_overlapping_paths_and_bad_project(self):
        settings = self.state.parent / "settings.json"
        data = {"source": str(self.source), "destination": str(self.archive)}
        settings.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual(downloads.load_config(settings)[3], "next_day")
        for extra in ({"vault": str(self.archive)}, {"projects": {"ref_": "../other"}}):
            settings.write_text(json.dumps({**data, **extra}), encoding="utf-8")
            with self.assertRaises(ValueError):
                downloads.load_config(settings)
