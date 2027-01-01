"""Standard-library unittest suite for skills/oss-scout/scripts/repo_cooldown.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "oss-scout" / "scripts" / "repo_cooldown.py"


def run_cli(home: Path, *args: str, stdin: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), "--home", str(home), *args],
        input=stdin,
        text=True,
        capture_output=True,
        check=True,
    )


class RepoCooldownTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.home = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_lane_rotates_and_wraps_around_per_record(self) -> None:
        expected = ["trending", "issues", "midsize", "trending", "issues"]
        for run_index, want_lane in enumerate(expected, start=1):
            lane = run_cli(self.home, "lane").stdout.strip()
            self.assertEqual(lane, want_lane)
            res = json.loads(
                run_cli(self.home, "record", "--today", "2026-01-01", stdin="[]").stdout
            )
            self.assertEqual(res, {"runs": run_index, "recorded": 0})

    def test_yielded_repo_cooldown_is_7_days_and_expires_on_day_8(self) -> None:
        payload = json.dumps([{"repo": "acme/widget", "reported": 2}])
        rec = json.loads(run_cli(self.home, "record", "--today", "2026-01-01", stdin=payload).stdout)
        self.assertEqual(rec, {"runs": 1, "recorded": 1})

        # Days 1..7 (Jan 1 .. Jan 7) remain on cooldown until 2026-01-08.
        for day in ("2026-01-01", "2026-01-07"):
            excluded = json.loads(run_cli(self.home, "exclude", "--today", day).stdout)
            self.assertEqual(excluded, [{"repo": "acme/widget", "until": "2026-01-08"}])

        # Day 8 (Jan 8) is eligible again.
        excluded_after = json.loads(run_cli(self.home, "exclude", "--today", "2026-01-08").stdout)
        self.assertEqual(excluded_after, [])

    def test_empty_repo_cooldown_is_21_days_and_expires_on_day_22(self) -> None:
        payload = json.dumps([{"repo": "acme/dry", "reported": 0}])
        run_cli(self.home, "record", "--today", "2026-01-01", stdin=payload)

        for day in ("2026-01-01", "2026-01-21"):
            excluded = json.loads(run_cli(self.home, "exclude", "--today", day).stdout)
            self.assertEqual(excluded, [{"repo": "acme/dry", "until": "2026-01-22"}])

        excluded_after = json.loads(run_cli(self.home, "exclude", "--today", "2026-01-22").stdout)
        self.assertEqual(excluded_after, [])

    def test_always_bypasses_cooldown_for_repo_and_owner_case_insensitively(self) -> None:
        payload = json.dumps(
            [
                {"repo": "Beta/One", "reported": 1},
                {"repo": "alpha/two", "reported": 0},
                {"repo": "gamma/three", "reported": 1},
            ]
        )
        run_cli(self.home, "record", "--today", "2026-01-01", stdin=payload)

        # Without --always, all three are excluded in case-insensitive repo order.
        all_excluded = json.loads(run_cli(self.home, "exclude", "--today", "2026-01-02").stdout)
        self.assertEqual(
            [r["repo"] for r in all_excluded],
            ["alpha/two", "Beta/One", "gamma/three"],
        )

        # --always matches exact owner/repo and bare owner case-insensitively.
        filtered = json.loads(
            run_cli(
                self.home,
                "exclude",
                "--today",
                "2026-01-02",
                "--always",
                "ALPHA/TWO, beta",
            ).stdout
        )
        self.assertEqual(filtered, [{"repo": "gamma/three", "until": "2026-01-08"}])

    def test_record_updates_existing_repo_outcome_and_accumulates_issues(self) -> None:
        first = json.dumps([{"repo": "org/tool", "reported": 2}])
        run_cli(self.home, "record", "--today", "2026-01-01", stdin=first)
        second = json.dumps([{"repo": "ORG/TOOL", "reported": 0}])
        run_cli(self.home, "record", "--today", "2026-01-05", stdin=second)

        # Outcome flipped to empty, so cooldown is now 21 days from 2026-01-05.
        excluded = json.loads(run_cli(self.home, "exclude", "--today", "2026-01-25").stdout)
        self.assertEqual(excluded, [{"repo": "org/tool", "until": "2026-01-26"}])

        state = json.loads((self.home / "state" / "repos.json").read_text(encoding="utf-8"))
        self.assertEqual(state["runs"], 2)
        self.assertEqual(len(state["repos"]), 1)
        self.assertEqual(state["repos"][0]["issues_reported"], 2)
        self.assertEqual(state["repos"][0]["last_outcome"], "empty")

    def test_missing_state_file_does_not_crash(self) -> None:
        self.assertEqual(run_cli(self.home, "lane").stdout.strip(), "trending")
        self.assertEqual(json.loads(run_cli(self.home, "exclude", "--today", "2026-01-01").stdout), [])

    def test_corrupt_state_file_falls_back_cleanly(self) -> None:
        state_file = self.home / "state" / "repos.json"
        state_file.parent.mkdir(parents=True, exist_ok=True)
        state_file.write_text("{not valid json", encoding="utf-8")

        self.assertEqual(run_cli(self.home, "lane").stdout.strip(), "trending")
        self.assertEqual(json.loads(run_cli(self.home, "exclude", "--today", "2026-01-01").stdout), [])

        payload = json.dumps([{"repo": "acme/recovered", "reported": 1}])
        res = json.loads(run_cli(self.home, "record", "--today", "2026-01-01", stdin=payload).stdout)
        self.assertEqual(res, {"runs": 1, "recorded": 1})
        excluded = json.loads(run_cli(self.home, "exclude", "--today", "2026-01-02").stdout)
        self.assertEqual(excluded, [{"repo": "acme/recovered", "until": "2026-01-08"}])


if __name__ == "__main__":
    unittest.main()
