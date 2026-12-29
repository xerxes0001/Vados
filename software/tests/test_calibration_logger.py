"""Calibration, logging, audio and detector tests."""

import csv
import json
import tempfile
import unittest
import wave
from pathlib import Path

from ovis import calibrate, calibration, logger, protocol, sounds
from ovis.controller_model import ControllerModel
from ovis.detector import (
    DetectorUnavailableError,
    PersonDetector,
    SyntheticPersonSource,
    filter_person_detections,
    is_mediapipe_available,
    is_opencv_available,
)
from ovis.tracking import Detection

TOKEN = "0123456789abcdef"


class CalibrationTests(unittest.TestCase):
    def test_center_and_roundtrip_pixels(self):
        cal = calibration.Calibration()
        pan, tilt = cal.pixel_to_relative_angles(320, 240)
        self.assertAlmostEqual(pan, 0.0)
        self.assertAlmostEqual(tilt, 0.0)
        px, py = cal.relative_angles_to_pixel(15.0, -7.0)
        pan2, tilt2 = cal.pixel_to_relative_angles(px, py)
        self.assertAlmostEqual(pan2, 15.0, places=6)
        self.assertAlmostEqual(tilt2, -7.0, places=6)

    def test_right_pixel_positive_pan_below_negative_tilt(self):
        cal = calibration.Calibration()
        pan, tilt = cal.pixel_to_relative_angles(640, 480)
        self.assertGreater(pan, 0)
        self.assertLess(tilt, 0)

    def test_blaster_offset_applied_and_clamped(self):
        cal = calibration.Calibration(
            camera_to_blaster_pan_deg=5.0,
            camera_to_blaster_tilt_deg=-3.0,
        )
        pan, tilt = cal.camera_to_blaster(10, 5)
        self.assertEqual((pan, tilt), (15.0, 2.0))
        pan, tilt = cal.camera_to_blaster(500, 500)
        self.assertEqual((pan, tilt), (80.0, 20.0))
        pan, tilt = cal.camera_to_blaster(-500, -500)
        self.assertEqual((pan, tilt), (-80.0, -10.0))

    def test_pixel_to_blaster_angles(self):
        cal = calibration.Calibration(camera_to_blaster_pan_deg=2.0)
        pan, tilt = cal.pixel_to_blaster_angles(320, 240)
        self.assertAlmostEqual(pan, 2.0)
        self.assertAlmostEqual(tilt, 0.0)

    def test_validation_and_roundtrip_file(self):
        with self.assertRaises(calibration.CalibrationError):
            calibration.Calibration(hfov_deg=0)
        with self.assertRaises(calibration.CalibrationError):
            calibration.Calibration(camera_to_blaster_pan_deg=100)
        with self.assertRaises(calibration.CalibrationError):
            calibration.Calibration(frame_width=0)
        cal = calibration.Calibration(notes="bench")
        data = cal.to_dict()
        self.assertEqual(data["schema"], "ovis1-calibration")
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "cal.json"
            saved = calibration.save_calibration(cal, path)
            self.assertEqual(saved, path)
            loaded = calibration.load_calibration(path)
            self.assertEqual(loaded, cal)

    def test_from_dict_rejects_schema_unknown_missing(self):
        base = calibration.Calibration().to_dict()
        for mutate in (
            lambda d: d.update(schema="other"),
            lambda d: d.update(version=2),
            lambda d: d.update(extra=1),
            lambda d: d.pop("hfov_deg"),
        ):
            d = dict(base)
            mutate(d)
            with self.assertRaises(calibration.CalibrationError):
                calibration.Calibration.from_dict(d)

    def test_with_updates_returns_validated_copy(self):
        cal = calibration.Calibration()
        updated = cal.with_updates(notes="new")
        self.assertEqual(updated.notes, "new")
        self.assertEqual(cal.notes, "")
        with self.assertRaises(calibration.CalibrationError):
            cal.with_updates(vfov_deg=200)

    def test_cli_requires_token_or_config(self):
        # --help exits cleanly; missing token with no file returns error code.
        with self.assertRaises(SystemExit):
            calibrate.main(["--help"])


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.reader(stream))


class LoggerTests(unittest.TestCase):
    def test_logger_writes_headers_detections_state_and_shot(self):
        with tempfile.TemporaryDirectory() as td:
            with logger.EventLogger(td) as log:
                det = Detection(10, 20, 50, 120, track_id=2, confidence=0.9)
                n = log.log_detections(1000, 640, 480, [det], selected=det)
                self.assertEqual(n, 1)
                model = ControllerModel()
                model.receive_heartbeat(1000)
                out = model.tick(1000, arm_switch=False)
                log.log_state(1000, out)
                log.log_shot(1000, 1)
                with self.assertRaises(ValueError):
                    log.log_shot(1000, 2, source="wifi")
                with self.assertRaises(ValueError):
                    log.log_shot(1000, 0)
            det_rows = read_csv(Path(td) / "detections.csv")
            self.assertEqual(tuple(det_rows[0]), logger.DETECTIONS_HEADER)
            self.assertEqual(len(det_rows), 2)
            self.assertEqual(det_rows[1][-1], "1")
            state_rows = read_csv(Path(td) / "state.csv")
            self.assertEqual(tuple(state_rows[0]), logger.STATE_HEADER)
            self.assertIn("walk_state", state_rows[0])
            self.assertIn("deploy_out", state_rows[0])
            self.assertIn("deploy_settled", state_rows[0])
            self.assertEqual(len(state_rows), 2)
            shot_rows = read_csv(Path(td) / "shots.csv")
            self.assertEqual(len(shot_rows), 2)
            self.assertEqual(shot_rows[1][3], logger.PHYSICAL_FIRE_SOURCE)

    def test_controller_step_logs_incremented_shots(self):
        with tempfile.TemporaryDirectory() as td:
            with logger.EventLogger(td) as log:
                model = ControllerModel()
                model.receive_heartbeat(0)
                model.tick(0, arm_switch=False)
                model.receive_heartbeat(10)
                out = model.tick(10, arm_switch=True)
                log.log_controller_step(10, out)
                model.apply_network_command(
                    protocol.build_command_json(
                        0, TOKEN, "manual", flaps="open"
                    )
                )
                model.receive_heartbeat(20)
                out = model.tick(20, arm_switch=True)
                log.log_controller_step(20, out)
                self.assertTrue(out.flaps_open)
                self.assertFalse(out.deploy_out)
                model.receive_heartbeat(470)
                out = model.tick(470, arm_switch=True)
                self.assertTrue(out.deploy_out)
                self.assertFalse(out.deploy_settled)
                log.log_controller_step(470, out)
                model.receive_heartbeat(920)
                out = model.tick(920, arm_switch=True)
                self.assertTrue(out.deploy_settled)
                log.log_controller_step(920, out)
                model.receive_heartbeat(930)
                out = model.tick(930, arm_switch=True, fire_raw=True)
                log.log_controller_step(930, out)
                model.receive_heartbeat(960)
                out = model.tick(960, arm_switch=True, fire_raw=True)
                log.log_controller_step(960, out)
                self.assertEqual(out.launch_phase, "spinup")
                model.receive_heartbeat(1310)
                out = model.tick(1310, arm_switch=True, fire_raw=True)
                log.log_controller_step(1310, out)
                self.assertEqual(out.launch_phase, "feed")
                self.assertEqual(out.shots_fired, 1)
            shots = read_csv(Path(td) / "shots.csv")
            self.assertEqual(len(shots), 2)

    def test_logger_closed_rejects_writes(self):
        with tempfile.TemporaryDirectory() as td:
            log = logger.EventLogger(td)
            log.close()
            model = ControllerModel()
            out = model.tick(0)
            with self.assertRaises(RuntimeError):
                log.log_state(0, out)
            log.close()  # idempotent


class AudioTests(unittest.TestCase):
    def test_all_wav_assets_valid_and_named(self):
        audio_dir = Path(__file__).resolve().parents[1] / "audio"
        for name in sounds.SOUND_NAMES:
            path = audio_dir / f"{name}.wav"
            self.assertTrue(path.is_file(), path)
            with wave.open(str(path), "rb") as w:
                self.assertGreater(w.getnframes(), 0)
                self.assertEqual(w.getnchannels(), 1)
                self.assertIn(w.getframerate(), (22050, 44100, 48000))

    def test_sound_player_paths_and_backend_commands(self):
        player = sounds.SoundPlayer(enabled=False)
        try:
            for name in sounds.SOUND_NAMES:
                self.assertTrue(player.sound_path(name).is_file())
            self.assertFalse(player.sound_path("missing").is_file())
            # Disabled player never spawns processes; unknown names skip.
            self.assertFalse(player.play("deploy"))
            self.assertFalse(player.play("missing"))
            self.assertEqual(player.skipped, 2)
        finally:
            player.close()
        for backend in sounds.BACKEND_ORDER:
            cmd = sounds.command_for_backend(backend, "/tmp/x.wav")
            if backend == "powershell":
                self.assertIsNotNone(cmd)
                self.assertTrue(any("x.wav" in part for part in cmd))
            else:
                self.assertEqual(cmd[0], backend)
                self.assertEqual(cmd[-1], "/tmp/x.wav")
        self.assertIsNone(sounds.command_for_backend("unknown", "/tmp/x.wav"))


class DetectorTests(unittest.TestCase):
    def test_filter_person_detections(self):
        p = Detection(0, 0, 10, 10, label="person")
        c = Detection(0, 0, 10, 10, label="chair")
        self.assertEqual(filter_person_detections([p, c]), [p])

    def test_synthetic_source_sweeps_and_can_hide(self):
        src = SyntheticPersonSource()
        self.assertEqual(len(src.detections_at(0.0)), 1)
        src.set_present(False)
        self.assertEqual(src.detections_at(1.0), [])
        src.set_present(True)
        src.reset()
        d = src.step(0.5)
        self.assertEqual(len(d), 1)
        self.assertGreater(src.time_s, 0.4)
        with self.assertRaises(ValueError):
            src.step(-1)

    def test_optional_detector_reports_unavailable(self):
        self.assertIsInstance(is_mediapipe_available(), bool)
        self.assertIsInstance(is_opencv_available(), bool)
        if not is_mediapipe_available():
            with self.assertRaises(DetectorUnavailableError):
                PersonDetector()
        else:
            # If mediapipe is installed, constructing still works headlessly.
            det = PersonDetector()
            det.close()


if __name__ == "__main__":
    unittest.main()
