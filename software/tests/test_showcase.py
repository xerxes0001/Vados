"""Deterministic full host simulation/showcase tests."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from ovis import showcase


class ShowcaseTests(unittest.TestCase):
    def test_showcase_passes_and_is_deterministic(self):
        first = showcase.run_showcase(tracking_seconds=2.0)
        second = showcase.run_showcase(tracking_seconds=2.0)
        self.assertTrue(first["passed"], first["failed_checks"])
        self.assertEqual(first["checks_passed"], first["checks_total"])
        self.assertEqual(first, second)
        self.assertEqual(first["physical_fire"]["flywheel_spinup_ms"], 350)
        self.assertEqual(first["physical_fire"]["feed_pulse_ms"], 250)
        self.assertEqual(first["physical_fire"]["flywheel_coast_ms"], 150)
        self.assertEqual(first["physical_fire"]["total_launch_ms"], 750)
        self.assertEqual(
            first["physical_fire"]["launch_phase_order"],
            ["spinup", "feed", "coast", "idle"],
        )
        self.assertTrue(first["physical_fire"]["hold_did_not_repeat"])
        self.assertEqual(first["network_guard"]["rejected_commands"], 2)
        self.assertEqual(first["walking"]["forward"]["phase_order"],
                         showcase.WALK_PHASE_ORDER)
        self.assertEqual(first["walking"]["forward"]["cycle_ms"], 1400)
        self.assertEqual(first["walking"]["turn_left"]["cycle_ms"], 1600)
        self.assertEqual(first["simulation_counters"]["walk_steps_completed"], 3)
        tracking = first["tracking_simulation"]
        self.assertEqual(tracking["telemetry_errors"], 0)
        self.assertEqual(tracking["rejected_commands"], 0)
        self.assertEqual(tracking["shots"], 1)
        self.assertEqual(tracking["final_state"], "ARMED")

    def test_cli_writes_json_and_markdown_reports(self):
        with tempfile.TemporaryDirectory() as td:
            json_out = Path(td) / "report.json"
            md_out = Path(td) / "SIMULATION.md"
            stdout = io.StringIO()
            with redirect_stdout(stdout):
                rc = showcase.main([
                    "--tracking-seconds", "2",
                    "--json-out", str(json_out),
                    "--markdown-out", str(md_out),
                ])
            self.assertEqual(rc, 0)
            report = json.loads(json_out.read_text(encoding="utf-8"))
            markdown = md_out.read_text(encoding="utf-8")
            self.assertTrue(report["passed"])
            self.assertEqual(json.loads(stdout.getvalue())["passed"], True)
            self.assertIn("Host simulation only", markdown)
            self.assertIn("**Result:** `PASS`", markdown)
            self.assertIn("What remains unverified", markdown)
            self.assertIn("disc_down", markdown)


if __name__ == "__main__":
    unittest.main()
