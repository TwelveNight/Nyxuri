"""Super+E tiles and focuses its new browser even with Strata already running."""
import os
import unittest
from unittest.mock import call, patch

from personal import niri_actions as actions
from tests.utils import TempEnv


class FileManagerTests(unittest.TestCase):
    def test_only_new_browser_is_tiled_and_focused_after_single_instance_launcher_exits(self):
        old = {"id": 10, "app_id": "io.github.lgse.Strata"}
        portal = {"id": 11, "app_id": "io.github.lgse.Strata.FileChooser"}
        new = {"id": 12, "app_id": "io.github.lgse.Strata"}
        with TempEnv() as ctx:
            binary = ctx.home / ".local/bin/strata"
            binary.write_text('#!/bin/sh\nprintf "%s" "$1" > "$HOME/strata-argument"\n')
            binary.chmod(0o755)
            with patch.dict(os.environ, PATH=str(binary.parent)), patch.object(actions, "query", side_effect=[[old], [old, portal], [old, portal, new]]) as query, patch.object(actions, "action") as action:
                actions.main("files")
            self.assertEqual((ctx.home / "strata-argument").read_text(), str(ctx.home))
            self.assertTrue(all(call.args == ("windows",) for call in query.call_args_list))
            self.assertEqual(action.call_args_list, [
                call("move-window-to-tiling", "--id", 12),
                call("focus-window", "--id", 12),
            ])
