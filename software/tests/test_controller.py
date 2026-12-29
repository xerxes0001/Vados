"""Safety and physical-FIRE state machine tests."""

import unittest

from ovis import protocol
from ovis.controller_model import (
    DEPLOY_SETTLE_MS,
    FEED_PULSE_MS,
    FIRE_DEBOUNCE_MS,
    FLYWHEEL_COAST_MS,
    FLYWHEEL_SPINUP_MS,
    HEARTBEAT_TIMEOUT_MS,
    LAUNCH_TOTAL_MS,
    WING_OPEN_SETTLE_MS,
    ControllerModel,
)

TOKEN = "0123456789abcdef"


class Harness:
    def __init__(self):
        self.model = ControllerModel()
        self.now = 0
        self.arm = False
        self.fire = False
        self.estop = False
        self.hb = True

    def step(self, dt=10, **kw):
        self.now += dt
        self.arm = kw.pop("arm", self.arm)
        self.fire = kw.pop("fire", self.fire)
        self.estop = kw.pop("estop", self.estop)
        hb = kw.pop("hb", self.hb)
        if hb:
            self.model.receive_heartbeat(self.now)
        return self.model.tick(
            self.now, arm_switch=self.arm, fire_raw=self.fire,
            estop_pressed=self.estop,
        )

    def command(self, seq=0, mode="manual", pan=0.0, tilt=0.0,
                flaps="open", hb=True, walk="none"):
        self.model.apply_network_command(
            protocol.build_command_json(
                seq, TOKEN, mode, pan=pan, tilt=tilt, flaps=flaps,
                hb=hb, walk=walk,
            )
        )

    def arm_now(self):
        # Ensure an off tick then an on edge with fresh heartbeat.
        self.step(arm=False)
        self.model.receive_heartbeat(self.now)
        self.arm = True
        return self.model.tick(self.now, arm_switch=True)


class SafetyTests(unittest.TestCase):
    def test_boot_disarmed_even_with_arm_switch_high(self):
        h = Harness()
        out = h.step(arm=True, hb=False)
        self.assertFalse(out.armed)
        self.assertEqual(out.state, "DISARMED")
        self.assertTrue(out.heartbeat_fault)
        self.assertTrue(out.freeze_aim)

    def test_arm_requires_edge_fresh_heartbeat_and_no_estop(self):
        h = Harness()
        h.step(arm=False)
        h.step(arm=True)  # edge with heartbeat
        out = h.step(arm=False)
        out = h.step(arm=True)
        self.assertTrue(out.armed)
        self.assertEqual(out.state, "ARMED")
        self.assertFalse(out.freeze_aim)
        # E-stop pressed blocks arming edge.
        h2 = Harness()
        h2.step(arm=False)
        h2.step(arm=True, estop=True)
        self.assertFalse(h2.model.tick(h2.now + 10, arm_switch=True, estop_pressed=True).armed)
        # No heartbeat (>300 ms stale) blocks arming edge.
        h3 = Harness()
        h3.step(arm=False)
        h3.hb = False
        h3.step(dt=HEARTBEAT_TIMEOUT_MS + 5, arm=False)
        h3.step(arm=True)
        self.assertFalse(h3.model.tick(h3.now + 10, arm_switch=True).armed)

    def test_network_command_cannot_arm_or_fire(self):
        h = Harness()
        h.command(mode="manual")
        out = h.step()
        self.assertFalse(out.armed)
        cmd = protocol.build_command_json(1, TOKEN, "manual")
        cmd["fire"] = True
        with self.assertRaises(protocol.ForbiddenKeyError):
            h.model.apply_network_command(cmd)
        self.assertFalse(h.model.tick(h.now, arm_switch=False).armed)

    def test_estop_latches_disarms_and_cycle_required(self):
        h = Harness()
        h.step(arm=False)
        out = h.step(arm=True)
        self.assertTrue(out.armed)
        out = h.step(estop=True)
        self.assertFalse(out.armed)
        self.assertTrue(out.estop_latched)
        self.assertEqual(out.state, "ESTOP")
        # Release without ARM cycle stays disarmed.
        out = h.step(estop=False)
        self.assertFalse(out.armed)
        self.assertTrue(out.estop_latched)
        # Cycle ARM off then on clears latch and arms.
        out = h.step(estop=False, arm=False)
        out = h.step(estop=False, arm=True)
        self.assertTrue(out.armed)
        self.assertEqual(out.state, "ARMED")

    def test_heartbeat_loss_freezes_and_requires_cycle(self):
        h = Harness()
        h.step(arm=False)
        out = h.step(arm=True)
        self.assertTrue(out.armed)
        out = h.step(hb=True)
        self.assertTrue(out.link_fresh)
        # Stale beyond 300 ms.
        h.hb = False
        out = h.step(HEARTBEAT_TIMEOUT_MS + 1)
        self.assertFalse(out.link_fresh)
        self.assertFalse(out.armed)
        self.assertTrue(out.freeze_aim)
        self.assertTrue(out.heartbeat_fault)
        # Heartbeat returns while ARM stays high: no re-arm without cycle.
        out = h.step(hb=True)
        self.assertTrue(out.link_fresh)
        self.assertFalse(out.armed)
        # Cycle off->on with fresh hb arms.
        out = h.step(arm=False)
        self.assertFalse(out.armed)
        h.model.receive_heartbeat(h.now)
        out = h.model.tick(h.now, arm_switch=True)
        self.assertTrue(out.armed)

    def test_network_aim_clamped_and_stow_resets(self):
        h = Harness()
        h.step(arm=False)
        h.step(arm=True)
        h.command(mode="manual", pan=80, tilt=-10, flaps="open")
        out = h.step()
        self.assertEqual((out.pan_target, out.tilt_target), (80.0, -10.0))
        self.assertTrue(out.flaps_open)
        self.assertFalse(out.deploy_out)
        h.command(seq=1, mode="track", pan=25, tilt=8)
        out = h.step()
        self.assertEqual(out.mode, "track")
        h.command(seq=2, mode="stow", pan=30, tilt=10)
        out = h.step()
        self.assertEqual(out.mode, "stow")
        self.assertEqual((out.pan_target, out.tilt_target), (0.0, 0.0))
        self.assertFalse(out.flaps_open)

    def test_wings_stay_stowed_while_disarmed(self):
        h = Harness()
        h.step(arm=False)
        h.command(mode="manual", flaps="open")
        out = h.step(arm=False)
        self.assertTrue(out.freeze_aim is False)
        self.assertFalse(out.flaps_open)
        self.assertFalse(out.deploy_out)
        self.assertFalse(out.deploy_settled)


class FireTests(unittest.TestCase):
    def armed_harness(self, *, stage=True):
        h = Harness()
        h.step(arm=False)
        h.step(arm=True)
        self.assertTrue(h.model.tick(h.now, arm_switch=True).armed)
        if stage:
            h.command(mode="manual", flaps="open")
            out = h.step(dt=10)
            self.assertTrue(out.flaps_open)
            self.assertFalse(out.deploy_out)
            out = h.step(dt=WING_OPEN_SETTLE_MS)
            self.assertTrue(out.deploy_out)
            self.assertFalse(out.deploy_settled)
            out = h.step(dt=DEPLOY_SETTLE_MS)
            self.assertTrue(out.deploy_out)
            self.assertTrue(out.deploy_settled)
        return h

    @staticmethod
    def press(h):
        # First tick sees raw transition; after debounce window the press is
        # stable and starts the spin-up phase on this tick.
        h.step(dt=10, fire=True)
        return h.step(dt=FIRE_DEBOUNCE_MS, fire=True)

    @staticmethod
    def release(h):
        h.step(dt=10, fire=False)
        h.step(dt=FIRE_DEBOUNCE_MS, fire=False)

    def test_one_press_one_flywheel_launch_sequence(self):
        h = self.armed_harness()
        base = h.model.tick(h.now, arm_switch=True).shots_fired
        out = self.press(h)
        # Debounced edge starts spin-up immediately; no shot yet.
        self.assertEqual(out.launch_phase, "spinup")
        self.assertTrue(out.flywheel_on)
        self.assertFalse(out.feed_active)
        self.assertEqual(out.shots_fired, base)
        self.assertEqual(out.launch_remaining_ms, LAUNCH_TOTAL_MS)
        self.assertEqual(LAUNCH_TOTAL_MS, FLYWHEEL_SPINUP_MS + FEED_PULSE_MS + FLYWHEEL_COAST_MS)

        # Spin-up lasts exactly 350 ms: feed starts and shot counts at 350 ms.
        out = h.step(dt=FLYWHEEL_SPINUP_MS - 10, fire=True)
        self.assertEqual(out.launch_phase, "spinup")
        self.assertTrue(out.flywheel_on)
        self.assertFalse(out.feed_active)
        self.assertEqual(out.shots_fired, base)
        self.assertEqual(out.launch_remaining_ms, FEED_PULSE_MS + FLYWHEEL_COAST_MS + 10)

        out = h.step(dt=10, fire=True)
        self.assertEqual(out.launch_phase, "feed")
        self.assertTrue(out.flywheel_on)
        self.assertTrue(out.feed_active)
        self.assertEqual(out.shots_fired, base + 1)
        self.assertEqual(out.launch_remaining_ms, FEED_PULSE_MS + FLYWHEEL_COAST_MS)

        # Feed pulse lasts exactly 250 ms, then pusher releases and motors coast.
        out = h.step(dt=FEED_PULSE_MS - 10, fire=True)
        self.assertEqual(out.launch_phase, "feed")
        self.assertTrue(out.feed_active)
        out = h.step(dt=10, fire=True)
        self.assertEqual(out.launch_phase, "coast")
        self.assertTrue(out.flywheel_on)
        self.assertFalse(out.feed_active)
        self.assertEqual(out.shots_fired, base + 1)
        self.assertEqual(out.launch_remaining_ms, FLYWHEEL_COAST_MS)

        # Coast lasts exactly 150 ms, then both motors stop and phase is idle.
        out = h.step(dt=FLYWHEEL_COAST_MS - 10, fire=True)
        self.assertEqual(out.launch_phase, "coast")
        self.assertTrue(out.flywheel_on)
        out = h.step(dt=10, fire=True)
        self.assertEqual(out.launch_phase, "idle")
        self.assertFalse(out.flywheel_on)
        self.assertFalse(out.feed_active)
        self.assertEqual(out.launch_remaining_ms, 0)
        self.assertEqual(out.shots_fired, base + 1)

        # Holding FIRE through and after completion never repeats.
        for _ in range(40):
            out = h.step(dt=10, fire=True)
            self.assertEqual(out.launch_phase, "idle")
            self.assertFalse(out.flywheel_on)
            self.assertEqual(out.shots_fired, base + 1)

        # Release and press again -> one new launch.
        self.release(h)
        out = self.press(h)
        self.assertEqual(out.launch_phase, "spinup")
        self.assertTrue(out.flywheel_on)
        self.assertEqual(out.shots_fired, base + 1)
        out = h.step(dt=FLYWHEEL_SPINUP_MS, fire=True)
        self.assertEqual(out.launch_phase, "feed")
        self.assertEqual(out.shots_fired, base + 2)

    def test_release_during_spinup_still_completes_one_latched_launch(self):
        h = self.armed_harness()
        self.press(h)
        self.release(h)  # operator taps FIRE; sequence stays latched
        out = h.step(dt=LAUNCH_TOTAL_MS, fire=False)
        self.assertEqual(out.launch_phase, "idle")
        self.assertFalse(out.flywheel_on)
        self.assertFalse(out.feed_active)
        self.assertEqual(out.shots_fired, 1)

    def test_press_during_launch_does_not_stack_or_extend(self):
        h = self.armed_harness()
        out = self.press(h)
        start_ms = h.now
        base = out.shots_fired
        self.assertEqual(out.launch_phase, "spinup")
        # Release and re-press while spin-up is still active.
        self.release(h)
        out = self.press(h)
        self.assertEqual(out.launch_phase, "spinup")
        self.assertEqual(out.shots_fired, base)
        self.assertEqual(out.launch_remaining_ms, LAUNCH_TOTAL_MS - (h.now - start_ms))
        # Original sequence finishes normally; re-press was ignored, not queued.
        out = h.step(dt=LAUNCH_TOTAL_MS - (h.now - start_ms), fire=True)
        self.assertEqual(out.launch_phase, "idle")
        self.assertFalse(out.flywheel_on)
        self.assertEqual(out.shots_fired, base + 1)
        for _ in range(20):
            out = h.step(dt=10, fire=True)
            self.assertEqual(out.shots_fired, base + 1)
            self.assertFalse(out.flywheel_on)
        # Only a fresh debounced press after idle starts another launch.
        self.release(h)
        out = self.press(h)
        self.assertEqual(out.launch_phase, "spinup")

    def test_debounce_ignores_short_glitch(self):
        h = self.armed_harness()
        base = h.model.tick(h.now, arm_switch=True).shots_fired
        h.fire = True
        h.now += 5
        h.model.receive_heartbeat(h.now)
        out = h.model.tick(h.now, arm_switch=True, fire_raw=True)
        self.assertEqual(out.launch_phase, "idle")
        self.assertFalse(out.flywheel_on)
        h.fire = False
        h.now += 10
        h.model.receive_heartbeat(h.now)
        out = h.model.tick(h.now, arm_switch=True, fire_raw=False)
        self.assertEqual(out.launch_phase, "idle")
        self.assertFalse(out.flywheel_on)
        self.assertEqual(out.shots_fired, base)

    def test_launch_aborted_by_estop_heartbeat_and_arm_loss_before_feed(self):
        # E-stop during spin-up: motors/pusher off, no shot counted.
        h = self.armed_harness()
        self.assertTrue(self.press(h).flywheel_on)
        out = h.step(dt=100, fire=True)
        self.assertEqual(out.launch_phase, "spinup")
        out = h.step(dt=10, fire=True, estop=True)
        self.assertFalse(out.flywheel_on)
        self.assertFalse(out.feed_active)
        self.assertEqual(out.launch_phase, "idle")
        self.assertEqual(out.shots_fired, 0)
        self.assertFalse(out.armed)
        self.assertEqual(out.state, "ESTOP")

        # Heartbeat loss during spin-up: abort, no shot counted.
        h2 = self.armed_harness()
        self.press(h2)
        h2.hb = False
        out = h2.step(dt=HEARTBEAT_TIMEOUT_MS + 1, fire=True)
        self.assertFalse(out.flywheel_on)
        self.assertFalse(out.feed_active)
        self.assertEqual(out.launch_phase, "idle")
        self.assertEqual(out.shots_fired, 0)
        self.assertFalse(out.armed)

        # ARM loss during spin-up: abort, no shot counted.
        h3 = self.armed_harness()
        self.press(h3)
        out = h3.step(dt=10, fire=True, arm=False)
        self.assertFalse(out.flywheel_on)
        self.assertFalse(out.feed_active)
        self.assertEqual(out.launch_phase, "idle")
        self.assertEqual(out.shots_fired, 0)
        self.assertFalse(out.armed)

    def test_estop_aborts_during_feed_and_during_coast(self):
        # During feed the shot was already counted; cut pusher + motors anyway.
        h = self.armed_harness()
        self.press(h)
        out = h.step(dt=FLYWHEEL_SPINUP_MS, fire=True)
        self.assertEqual(out.launch_phase, "feed")
        self.assertEqual(out.shots_fired, 1)
        out = h.step(dt=10, fire=True, estop=True)
        self.assertFalse(out.flywheel_on)
        self.assertFalse(out.feed_active)
        self.assertEqual(out.launch_phase, "idle")
        self.assertEqual(out.shots_fired, 1)
        self.assertEqual(out.state, "ESTOP")

        # During coast, motors must cut immediately on heartbeat loss.
        h2 = self.armed_harness()
        self.press(h2)
        out = h2.step(dt=FLYWHEEL_SPINUP_MS + FEED_PULSE_MS, fire=True)
        self.assertEqual(out.launch_phase, "coast")
        self.assertTrue(out.flywheel_on)
        h2.hb = False
        out = h2.step(dt=HEARTBEAT_TIMEOUT_MS + 1, fire=True)
        self.assertFalse(out.flywheel_on)
        self.assertFalse(out.feed_active)
        self.assertEqual(out.launch_phase, "idle")
        self.assertEqual(out.shots_fired, 1)

    def test_disarmed_fire_never_launches(self):
        h = Harness()
        out = h.step(fire=True, arm=False)
        self.assertFalse(out.flywheel_on)
        self.assertFalse(out.feed_active)
        self.assertEqual(out.launch_phase, "idle")
        self.assertEqual(out.shots_fired, 0)
        h.step(dt=500, fire=True, arm=False)
        out = h.step(dt=500, fire=True, arm=False)
        self.assertFalse(out.flywheel_on)
        self.assertEqual(out.shots_fired, 0)

    def test_fire_held_through_arm_requires_release(self):
        h = Harness()
        h.step(arm=False)
        h.step(dt=10, fire=True, arm=False)
        h.step(dt=FIRE_DEBOUNCE_MS, fire=True, arm=False)
        # Hold fire and raise arm edge.
        h.model.receive_heartbeat(h.now)
        out = h.model.tick(h.now + 5, arm_switch=True, fire_raw=True)
        self.assertTrue(out.armed)
        self.assertTrue(out.fire_release_required)
        self.assertFalse(out.flywheel_on)
        self.assertEqual(out.launch_phase, "idle")
        # Open wings and let the carriage deploy while FIRE remains held.
        h.now += 5
        h.command(mode="manual", flaps="open")
        h.model.receive_heartbeat(h.now)
        out = h.model.tick(h.now, arm_switch=True, fire_raw=True)
        self.assertTrue(out.flaps_open)
        for delta, expected_settled in (
            (WING_OPEN_SETTLE_MS, False),
            (DEPLOY_SETTLE_MS, True),
        ):
            h.now += delta
            h.model.receive_heartbeat(h.now)
            out = h.model.tick(h.now, arm_switch=True, fire_raw=True)
            self.assertEqual(out.deploy_settled, expected_settled)
        self.assertTrue(out.deploy_out)
        self.assertFalse(out.flywheel_on)
        # Release (debounced), then press (debounced) -> launches.
        h.now += 10
        h.model.receive_heartbeat(h.now)
        out = h.model.tick(h.now, arm_switch=True, fire_raw=False)
        self.assertTrue(out.fire_release_required)  # release not yet debounced
        h.now += FIRE_DEBOUNCE_MS
        h.model.receive_heartbeat(h.now)
        out = h.model.tick(h.now, arm_switch=True, fire_raw=False)
        self.assertFalse(out.fire_release_required)
        h.now += 10
        h.model.receive_heartbeat(h.now)
        out = h.model.tick(h.now, arm_switch=True, fire_raw=True)
        self.assertFalse(out.flywheel_on)
        h.now += FIRE_DEBOUNCE_MS
        h.model.receive_heartbeat(h.now)
        out = h.model.tick(h.now, arm_switch=True, fire_raw=True)
        self.assertEqual(out.launch_phase, "spinup")
        self.assertTrue(out.flywheel_on)
        self.assertEqual(out.shots_fired, 0)
        h.now += FLYWHEEL_SPINUP_MS
        h.model.receive_heartbeat(h.now)
        out = h.model.tick(h.now, arm_switch=True, fire_raw=True)
        self.assertEqual(out.launch_phase, "feed")
        self.assertEqual(out.shots_fired, 1)

    def test_fire_waits_for_wings_and_carriage_deploy_to_settle(self):
        h = self.armed_harness(stage=False)
        h.command(mode="manual", flaps="open")
        out = h.step(dt=10)
        self.assertTrue(out.flaps_open)
        self.assertFalse(out.deploy_out)
        self.assertFalse(out.deploy_settled)
        # Press during wing-open settle is ignored (no queued shot).
        out = self.press(h)
        self.assertEqual(out.launch_phase, "idle")
        self.assertFalse(out.flywheel_on)
        self.assertEqual(out.shots_fired, 0)
        self.release(h)
        # Advance into carriage deploying but before DEPLOY_SETTLE_MS.
        out = h.step(dt=WING_OPEN_SETTLE_MS)
        self.assertTrue(out.deploy_out)
        self.assertFalse(out.deploy_settled)
        out = self.press(h)
        self.assertEqual(out.launch_phase, "idle")
        self.assertEqual(out.shots_fired, 0)
        self.release(h)
        # Carriage settled: a fresh debounced press starts the sequence.
        out = h.step(dt=DEPLOY_SETTLE_MS)
        self.assertTrue(out.deploy_out)
        self.assertTrue(out.deploy_settled)
        out = self.press(h)
        self.assertEqual(out.launch_phase, "spinup")
        self.assertTrue(out.flywheel_on)
        self.assertEqual(out.shots_fired, 0)
        out = h.step(dt=FLYWHEEL_SPINUP_MS, fire=True)
        self.assertEqual(out.launch_phase, "feed")
        self.assertTrue(out.feed_active)
        self.assertEqual(out.shots_fired, 1)

    def test_close_and_faults_stow_carriage_before_wings_close(self):
        triggers = (
            ("close", {"arm": True, "fire": False}, "close"),
            ("disarm", {"arm": False, "fire": False}, "arm"),
            ("estop", {"arm": True, "fire": False, "estop": True}, "estop"),
        )
        for name, kwargs, kind in triggers:
            with self.subTest(trigger=name):
                h = self.armed_harness()
                out = self.press(h)
                self.assertEqual(out.launch_phase, "spinup")
                if kind == "close":
                    h.command(seq=1, mode="manual", flaps="closed")
                    out = h.step(dt=10)
                else:
                    out = h.step(dt=10, **kwargs)
                self.assertFalse(out.flywheel_on)
                self.assertFalse(out.feed_active)
                self.assertEqual(out.launch_phase, "idle")
                self.assertEqual(out.shots_fired, 0)
                self.assertFalse(out.deploy_out)
                self.assertTrue(out.flaps_open)  # wings hold while stowing
                self.assertFalse(out.deploy_settled)
                # Wings remain open during DEPLOY_SETTLE_MS stow.
                out = h.step(dt=DEPLOY_SETTLE_MS - 10)
                self.assertFalse(out.deploy_out)
                self.assertTrue(out.flaps_open)
                # After the stow settle, wings close.
                out = h.step(dt=10)
                self.assertFalse(out.flaps_open)
                self.assertFalse(out.deploy_out)
                self.assertFalse(out.deploy_settled)

    def test_heartbeat_loss_stows_carriage_then_closes_wings(self):
        h = self.armed_harness()
        self.press(h)
        h.hb = False
        out = h.step(dt=HEARTBEAT_TIMEOUT_MS + 1, fire=True)
        self.assertFalse(out.armed)
        self.assertFalse(out.flywheel_on)
        self.assertFalse(out.feed_active)
        self.assertEqual(out.shots_fired, 0)
        self.assertFalse(out.deploy_out)
        self.assertTrue(out.freeze_aim)
        self.assertTrue(out.flaps_open)  # staged wing hold during stow
        out = h.step(dt=DEPLOY_SETTLE_MS - 10, hb=False)
        self.assertTrue(out.flaps_open)
        out = h.step(dt=10, hb=False)
        self.assertFalse(out.flaps_open)

    def test_fire_blocked_while_closing_during_launch_aborts(self):
        h = self.armed_harness()
        out = self.press(h)
        self.assertEqual(out.launch_phase, "spinup")
        h.command(seq=1, mode="manual", flaps="closed")
        out = h.step(dt=10, fire=True)
        self.assertFalse(out.flywheel_on)
        self.assertEqual(out.launch_phase, "idle")
        self.assertEqual(out.shots_fired, 0)
        # A fresh press during wings-closing/stow does not fire.
        self.release(h)
        out = self.press(h)
        self.assertEqual(out.launch_phase, "idle")
        self.assertEqual(out.shots_fired, 0)

if __name__ == "__main__":
    unittest.main()
