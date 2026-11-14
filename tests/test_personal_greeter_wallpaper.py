"""Exercise atomic Greeter background updates against a private filesystem."""
import os
from pathlib import Path
import unittest
from unittest.mock import patch

from personal import wallpaper
from tests.utils import TempEnv


class TestPersonalGreeterWallpaper(unittest.TestCase):
    def test_unconfigured_greeter_does_not_create_system_directories(self):
        with TempEnv() as ctx:
            directory = ctx.home / "case"
            directory.mkdir()
            target = Path(directory) / "unconfigured/background"
            with patch.object(wallpaper, "GREETER_BACKGROUND", target):
                self.assertFalse(wallpaper.sync_greeter(Path(directory) / "missing"))
            self.assertFalse(target.parent.exists())

    def test_same_path_content_changes_are_atomic_and_group_readable(self):
        with TempEnv() as ctx:
            directory = ctx.home / "case"
            directory.mkdir()
            source = Path(directory) / "preview.webp"
            target = Path(directory) / "greeter/background"
            target.parent.mkdir()
            source.write_bytes(b"first-image")
            with patch.object(wallpaper, "GREETER_BACKGROUND", target):
                self.assertTrue(wallpaper.sync_greeter(source))
                self.assertEqual(target.read_bytes(), source.read_bytes())
                self.assertEqual(target.stat().st_mode & 0o777, 0o640)
                self.assertEqual(target.stat().st_gid, target.parent.stat().st_gid)
                before = target.stat().st_ino
                self.assertFalse(wallpaper.sync_greeter(source))
                self.assertEqual(target.stat().st_ino, before)
                with target.open("rb") as previous:
                    source.write_bytes(b"second-image")
                    self.assertTrue(wallpaper.sync_greeter(source))
                    self.assertEqual(previous.read(), b"first-image")
                    self.assertEqual(target.read_bytes(), b"second-image")
                    self.assertNotEqual(target.stat().st_ino, before)
                self.assertEqual(list(target.parent.iterdir()), [target])

    def test_missing_source_preserves_previous_background(self):
        with TempEnv() as ctx:
            directory = ctx.home / "case"
            directory.mkdir()
            target = Path(directory) / "background"
            target.write_bytes(b"existing-image")
            with patch.object(wallpaper, "GREETER_BACKGROUND", target):
                with self.assertRaises(FileNotFoundError):
                    wallpaper.sync_greeter(Path(directory) / "missing")
            self.assertEqual(target.read_bytes(), b"existing-image")
            self.assertEqual(list(target.parent.iterdir()), [target])

    @unittest.skipIf(os.geteuid() == 0, "requires real unprivileged filesystem permissions")
    def test_failed_publish_cleans_temporary_file(self):
        with TempEnv() as ctx:
            directory = ctx.home / "case"
            directory.mkdir()
            source = Path(directory) / "preview.webp"
            source.write_bytes(b"new-image")
            target = Path(directory) / "background"
            # Renaming a regular file onto a directory fails after staging it.
            target.mkdir()
            with patch.object(wallpaper, "GREETER_BACKGROUND", target):
                with self.assertRaises(IsADirectoryError):
                    wallpaper.sync_greeter(source)
            self.assertTrue(target.is_dir())
            self.assertEqual(sorted(p.name for p in Path(directory).iterdir()), ["background", "preview.webp"])
