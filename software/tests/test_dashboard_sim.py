"""DashboardCore, simulation loop and end-to-end protocol tests."""

import json
import tempfile
import unittest
from pathlib import Path

from ovis import dashboard, protocol, sim
from ovis.controller_model import ControllerModel

TOKEN = "0123456789abcdef"


class DashboardCoreTests(unittest.TestCase):
    def test_start_stow_and_command_has_no_arm_or_fire(self):
        core = dashboard.DashboardCore(TOKEN)
        frame = core.next_command()
        self.assertNotIn(b"arm", frame)
        self.assertNotIn(b"fire", frame)
        cmd = protocol.parse_command(frame)
        self.assertEqual(cmd["mode"], "stow")
        self.assertEqual(cmd["walk"], "none")
        self.assertEqual(cmd["seq"], 0)
        self.assertEqual(protocol.parse_command(core.next_command())["seq"], 1)

    def test_manual_aim_clamped_and_flaps(self):
        core = dashboard.DashboardCore(TOKEN)
        core.set_manual(200, -50)
        cmd = protocol.parse_command(core.next_command())
        self.assertEqual(cmd["mode"], "manual")
        self.assertEqual(cmd["pan"], 80.0)
        self.assertEqual(cmd["tilt"], -10.0)
        self.assertEqual(cmd["flaps"], "open")
        with self.assertRaises(ValueError):
            core.set_manual(float("nan"), 0)

    def test_deploy_stow_tracking_transitions(self):
        core = dashboard.DashboardCore(TOKEN)
        core.deploy()
        self.assertEqual(core.mode, "track")
        self.assertTrue(core.tracking_enabled)
        self.assertEqual(protocol.parse_command(core.next_command())["flaps"], "open")
        core.set_tracking(False)
        self.assertEqual(core.mode, "manual")
        core.set_tracking(True)
        self.assertEqual(core.mode, "track")
        core.stow()
        self.assertEqual(core.mode, "stow")
        cmd = protocol.parse_command(core.next_command())
        self.assertEqual((cmd["pan"], cmd["tilt"], cmd["flaps"]), (0, 0, "closed"))

    def test_click_lock_validation(self):
        core = dashboard.DashboardCore(TOKEN)
        core.set_click_lock((100, 200))
        self.assertEqual(core.click_lock, (100.0, 200.0))
        core.set_click_lock(None)
        self.assertIsNone(core.click_lock)
        for bad in ((1,), (-1, 2), (float("inf"), 0)):
            with self.assertRaises(ValueError):
                core.set_click_lock(bad)

    def test_telemetry_events_link_timeout_and_snapshot(self):
        core = dashboard.DashboardCore(TOKEN)
        t = protocol.build_telemetry({
            "state": "ARMED", "armed": True, "estop": False,
            "estop_latched": False, "link": True, "shots": 1,
        })
        core.handle_telemetry(t, now_ms=100)
        self.assertTrue(core.link_ok)
        self.assertEqual(core.state_label, "ARMED")
        snap = core.snapshot()
        self.assertTrue(snap["armed"])
        self.assertEqual(snap["shots"], 1)
        self.assertTrue(any("state ARMED" in e for e in snap["events"]))
        self.assertTrue(any("shot count 0->1" in e for e in snap["events"]))
        core.handle_telemetry(
            protocol.build_telemetry({"state": "ESTOP", "estop": True,
                                      "estop_latched": True, "shots": 1}),
            now_ms=200,
        )
        self.assertTrue(any("ESTOP pressed" in e for e in core.events))
        self.assertTrue(any("state ARMED->ESTOP" in e for e in core.events))
        core.mark_link_timeout(300)
        self.assertFalse(core.link_ok)
        self.assertEqual(core.state_label, "NO LINK")
        self.assertTrue(any("link timeout" in e for e in core.events))

    def test_malformed_telemetry_raises(self):
        core = dashboard.DashboardCore(TOKEN)
        with self.assertRaises(protocol.TelemetryError):
            core.handle_telemetry(b"nope")

    def test_token_validation(self):
        with self.assertRaises(protocol.ProtocolError):
            dashboard.DashboardCore("bad")


class SimulationTests(unittest.TestCase):
    def test_invalid_parameters_raise(self):
        with self.assertRaises(ValueError):
            sim.run_simulation(0)
        with self.assertRaises(ValueError):
            sim.run_simulation(1, fps=0)
        with self.assertRaises(ValueError):
            sim.run_simulation(1, link="bogus")

    def test_run_simulation_fake_link_tracks_and_logs(self):
        with tempfile.TemporaryDirectory() as td:
            summary = sim.run_simulation(
                1.0, fps=20.0, token=TOKEN, link="fake",
                log_dir=td, tracking_enabled=True,
            )
            self.assertGreater(summary.commands_sent, 0)
            self.assertEqual(summary.telemetry_errors, 0)
            self.assertGreater(summary.telemetry_received, 0)
            self.assertTrue((Path(td) / "detections.csv").is_file())
            self.assertTrue((Path(td) / "state.csv").is_file())
            self.assertTrue((Path(td) / "shots.csv").is_file())
            self.assertIn(summary.final_state, ("DISARMED", "ESTOP"))

    def test_run_simulation_physical_fire_only_when_scripted(self):
        # Tracking opens the wings and deploys the carriage; ARM at 400 ms,
        # wings settle at 850 ms, carriage settles at 1300 ms, then FIRE.
        armed_summary = sim.run_simulation(
            2.0, fps=20.0, token=TOKEN, link="fake",
            tracking_enabled=True,
            physical_arm_fn=lambda t: t >= 400,
            physical_fire_fn=lambda t: 1400 <= t < 2200,
        )
        self.assertEqual(armed_summary.shots, 1)
        # FIRE before wing+deploy settle is ignored (no queued shot).
        early_summary = sim.run_simulation(
            2.0, fps=20.0, token=TOKEN, link="fake",
            tracking_enabled=True,
            physical_arm_fn=lambda t: t >= 400,
            physical_fire_fn=lambda t: 900 <= t < 1050,
        )
        self.assertEqual(early_summary.shots, 0)
        no_arm = sim.run_simulation(
            1.0, fps=20.0, token=TOKEN, link="fake",
            tracking_enabled=False,
            physical_fire_fn=lambda t: 100 <= t < 300,
        )
        self.assertEqual(no_arm.shots, 0)

    def test_fake_robot_link_enforces_token_and_sequence(self):
        link = sim.FakeRobotLink(TOKEN)
        out = link.receive_command(
            protocol.build_command(0, TOKEN, "manual", hb=True), 0
        )
        self.assertEqual(out.state, "DISARMED")
        with self.assertRaises(protocol.SequenceError):
            link.receive_command(protocol.build_command(0, TOKEN, "manual", hb=True), 10)
        with self.assertRaises(protocol.TokenMismatchError):
            link.receive_command(
                protocol.build_command(1, "ffffffffffffffff", "manual", hb=True), 10
            )
        # Heartbeat timeout reflected after >300 ms.
        out = link.receive_command(protocol.build_command(2, TOKEN, "manual", hb=True), 500)
        self.assertTrue(out.link_fresh)
        out = link.controller.tick(1000)
        self.assertFalse(out.link_fresh)
        self.assertTrue(out.heartbeat_frozen if hasattr(out, "heartbeat_frozen") else out.freeze_aim)

    def test_simulation_to_reference_model_end_to_end(self):
        """Commands from DashboardCore drive ControllerModel via fake link."""
        core = dashboard.DashboardCore(TOKEN)
        core.deploy()
        model = ControllerModel()
        rx = protocol.CommandReceiver(TOKEN)
        now = 0
        for _ in range(5):
            model.receive_heartbeat(now)
            cmd = rx.accept(core.next_command())
            model.apply_network_command(cmd)
            out = model.tick(now, arm_switch=False)
            now += 20
        self.assertEqual(out.mode, "track")
        self.assertFalse(out.armed)
        self.assertEqual(out.shots_fired, 0)


if __name__ == "__main__":
    unittest.main()
