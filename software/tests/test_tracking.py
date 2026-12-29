"""Tracking PD, deadband, limits and target-loss tests."""

import math
import unittest

from ovis.tracking import (
    Detection,
    TrackingController,
    select_target,
)


def person(cx, cy, w=80, h=200, **kw):
    return Detection(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, **kw)


class SelectionTests(unittest.TestCase):
    def test_empty_returns_none(self):
        self.assertIsNone(select_target([]))

    def test_clicked_target_preferred_inside_box(self):
        a = person(100, 200)
        b = person(500, 200)
        self.assertEqual(select_target([a, b], clicked=(100, 200)), a)
        self.assertEqual(select_target([a, b], clicked=(500, 200)), b)
        # Explicit click that hits nobody returns None (un-lock).
        self.assertIsNone(select_target([a, b], clicked=(1, 1)))

    def test_non_person_ignored_if_possible(self):
        chair = Detection(100, 100, 200, 300, label="chair", confidence=0.99)
        p = person(450, 220)
        self.assertEqual(select_target([chair, p]), p)

    def test_confidence_and_area_influence_selection(self):
        small = person(300, 200, w=40, h=80, confidence=0.99)
        big = person(320, 200, w=90, h=220, confidence=0.6)
        chosen = select_target([small, big])
        self.assertIn(chosen, (small, big))

    def test_detection_validation(self):
        with self.assertRaises(ValueError):
            Detection(10, 10, 5, 20)
        with self.assertRaises(ValueError):
            Detection(0, 0, 10, 10, confidence=1.5)
        with self.assertRaises(ValueError):
            Detection(0, 0, float("nan"), 10)


class TrackingTests(unittest.TestCase):
    def test_deadband_around_center_holds_aim(self):
        tr = TrackingController(initial_pan=0, initial_tilt=0)
        out = tr.update(0.05, [person(322, 242)])  # inside 19.2 px deadband
        self.assertTrue(out.deadband)
        self.assertEqual(out.error_px, (0.0, 0.0))
        self.assertAlmostEqual(out.pan_deg, 0.0, places=6)
        self.assertAlmostEqual(out.tilt_deg, 0.0, places=6)

    def test_target_right_moves_pan_positive(self):
        tr = TrackingController(initial_pan=0, initial_tilt=0)
        out = tr.update(0.05, [person(500, 240)])
        self.assertEqual(out.state, "TRACK")
        self.assertGreater(out.pan_deg, 0.0)
        self.assertGreater(out.pan_vel_dps, 0.0)
        self.assertLess(out.pan_deg, 80.0)

    def test_target_above_moves_tilt_positive(self):
        tr = TrackingController(initial_pan=0, initial_tilt=0)
        out = tr.update(0.05, [person(320, 80)])
        self.assertGreater(out.tilt_deg, 0.0)
        self.assertGreater(out.tilt_vel_dps, 0.0)

    def test_target_below_moves_tilt_negative_clamped(self):
        tr = TrackingController(initial_pan=0, initial_tilt=0)
        for _ in range(100):
            out = tr.update(0.05, [person(320, 470)])
        self.assertGreaterEqual(out.tilt_deg, -10.0)
        self.assertLessEqual(out.tilt_deg, 20.0)
        self.assertLess(out.tilt_deg, 0.0)

    def test_pan_rate_limit_respected(self):
        tr = TrackingController(initial_pan=0, initial_tilt=0, pan_rate_limit=10.0)
        out = tr.update(0.1, [person(620, 240)])
        self.assertLessEqual(abs(out.pan_vel_dps), 10.0 + 1e-9)
        self.assertLessEqual(abs(out.pan_deg), 1.0 + 1e-9)

    def test_pan_limits_clamped(self):
        tr = TrackingController(initial_pan=0, initial_tilt=0)
        for _ in range(2000):
            out = tr.update(0.05, [person(639, 240)])
        self.assertLessEqual(out.pan_deg, 80.0)
        self.assertGreaterEqual(out.pan_deg, -80.0)

    def test_clicked_lock_overrides_largest(self):
        tr = TrackingController(initial_pan=0, initial_tilt=0)
        left = person(150, 240, w=70, h=180)
        right = person(520, 240, w=90, h=220)
        out = tr.update(0.05, [left, right], clicked=(150, 240))
        self.assertEqual(out.target, left)
        self.assertLess(out.pan_deg, 0.0)

    def test_target_loss_hold_then_scan(self):
        tr = TrackingController(initial_pan=0, initial_tilt=0, target_lost_hold_s=0.5)
        out = tr.update(0.1, [person(500, 240)])
        self.assertEqual(out.state, "TRACK")
        pan_after_track = out.pan_deg
        # Loss 0.2 s -> HOLD, no velocity.
        out = tr.update(0.2, [])
        self.assertEqual(out.state, "HOLD")
        self.assertAlmostEqual(out.pan_deg, pan_after_track, places=6)
        self.assertIsNone(out.target)
        # Loss beyond hold -> SCAN with slow motion.
        out = tr.update(0.5, [])
        self.assertEqual(out.state, "SCAN")
        self.assertIsNotNone(out.target_lost_s)
        self.assertGreaterEqual(out.target_lost_s, 0.7)

    def test_invalid_update_arguments(self):
        tr = TrackingController()
        for bad in (0, -0.1, float("nan"), True):
            with self.assertRaises((ValueError, TypeError)):
                tr.update(bad, [])
        with self.assertRaises(ValueError):
            TrackingController(frame_width=0)
        with self.assertRaises(ValueError):
            TrackingController(kp=-1)

    def test_reset_clears_velocity_state(self):
        tr = TrackingController(initial_pan=0, initial_tilt=0)
        tr.update(0.05, [person(600, 240)])
        tr.reset(pan_deg=10, tilt_deg=5)
        self.assertEqual(tr.pan_deg, 10)
        self.assertEqual(tr.tilt_deg, 5)
        self.assertEqual(tr.pan_vel_dps, 0.0)
        out = tr.update(0.05, [])
        self.assertEqual(out.state, "HOLD")


if __name__ == "__main__":
    unittest.main()
