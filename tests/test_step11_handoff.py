from pathlib import Path
import subprocess
import sys

from .helpers import AppTest


ROOT = Path(__file__).resolve().parents[1]


class HandoffTests(AppTest):
    def test_cli_exposes_eleven_specified_commands(self):
        result = self.app.test_cli_runner().invoke(args=["--help"])
        self.assertEqual(result.exit_code, 0, result.output)
        commands = {
            "init-db", "create-admin", "reset-mfa", "seed-demo", "load-zips",
            "set-setting", "send-reminders", "retry-emails", "backup",
            "restore-backup", "purge-old",
        }
        for command in commands:
            self.assertIn(command, result.output)
        self.assertEqual(len(commands), 11)

    def test_handoff_files_exist_and_do_not_claim_live_completion(self):
        for name in (
            "ADMINISTRATOR_GUIDE.md", "USER_GUIDE.md", "TECHNICAL_HELPER_GUIDE.md",
            "GO_LIVE.md", "TEST_RECORD.md", "ACCOUNT_LIST.md", "OPEN_QUESTIONS.md",
        ):
            self.assertTrue((ROOT / "docs" / name).is_file(), name)
        go_live = (ROOT / "docs" / "GO_LIVE.md").read_text(encoding="utf-8")
        self.assertIn("Not run; no live host", go_live)

    def test_timing_script_rejects_missing_url_without_network(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "timing.py")],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("Usage:", result.stderr)
