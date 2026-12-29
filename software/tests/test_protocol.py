"""Protocol framing, validation, CRC, token and sequence tests."""

import json
import unittest

from ovis import protocol

TOKEN = "0123456789abcdef"


class ProtocolFrameTests(unittest.TestCase):
    def test_encode_decode_roundtrip(self):
        payload = protocol.compact_json({"a": 1, "b": "x"})
        frame = protocol.encode_frame(payload)
        self.assertTrue(frame.startswith(b"OVIS1|"))
        self.assertTrue(frame.endswith(b"\n"))
        self.assertEqual(len(frame.split(b"|")[1]), 8)
        self.assertEqual(protocol.decode_frame(frame), payload)

    def test_crc32_known_vector(self):
        self.assertEqual(protocol.crc32_hex(b"123456789"), "cbf43926")

    def test_bad_magic_rejected(self):
        frame = protocol.encode_frame(b"{}").replace(b"OVIS1", b"OVIS2", 1)
        with self.assertRaises(protocol.FrameFormatError):
            protocol.decode_frame(frame)

    def test_corrupted_payload_fails_crc(self):
        frame = bytearray(protocol.encode_frame(b'{"a":1}'))
        idx = frame.rfind(b"1")
        frame[idx] = ord("2")
        with self.assertRaises(protocol.ChecksumError):
            protocol.decode_frame(bytes(frame))

    def test_truncated_or_missing_newline(self):
        frame = protocol.encode_frame(b"{}")[:-1]
        with self.assertRaises(protocol.FrameFormatError):
            protocol.decode_frame(frame)

    def test_payload_with_pipe_or_newline_refused(self):
        for bad in (b"a|b", b"a\nb", b""):
            with self.assertRaises(protocol.FrameFormatError):
                protocol.encode_frame(bad)

    def test_extra_pipe_field_rejected(self):
        frame = b"OVIS1|" + protocol.crc32_hex(b"{}").encode() + b"|{}|x\n"
        with self.assertRaises(protocol.FrameFormatError):
            protocol.decode_frame(frame)

    def test_compact_json_rejects_nan(self):
        with self.assertRaises(protocol.FrameFormatError):
            protocol.compact_json({"x": float("nan")})


class CommandTests(unittest.TestCase):
    def test_build_and_parse_command(self):
        frame = protocol.build_command(
            42, TOKEN, "manual", pan=12.5, tilt=-4, flaps="open", hb=True,
            walk="forward",
        )
        cmd = protocol.parse_command(frame)
        self.assertEqual(cmd["v"], 1)
        self.assertEqual(cmd["seq"], 42)
        self.assertEqual(cmd["token"], TOKEN)
        self.assertEqual(cmd["mode"], "manual")
        self.assertEqual(cmd["pan"], 12.5)
        self.assertEqual(cmd["tilt"], -4.0)
        self.assertEqual(cmd["flaps"], "open")
        self.assertTrue(cmd["hb"])
        self.assertEqual(cmd["walk"], "forward")
        self.assertNotIn(b"arm", frame)

    def test_walk_defaults_none_and_missing_walk_accepted(self):
        frame = protocol.build_command(1, TOKEN, "manual")
        self.assertEqual(protocol.parse_command(frame)["walk"], "none")
        raw = protocol.build_command_json(2, TOKEN, "manual")
        raw.pop("walk")
        parsed = protocol.validate_command_fields(raw)
        self.assertEqual(parsed["walk"], "none")

    def test_all_walk_states_valid_and_bad_rejected(self):
        for i, walk in enumerate(protocol.WALK_STATES):
            cmd = protocol.build_command_json(i, TOKEN, "manual", walk=walk)
            self.assertEqual(cmd["walk"], walk)
        with self.assertRaises(protocol.FieldValidationError):
            protocol.build_command_json(0, TOKEN, "manual", walk="jump")

    def test_forbidden_keys_rejected_case_and_nesting(self):
        base = protocol.build_command_json(0, TOKEN, "manual")
        for key in ("arm", "FIRE", " trigger ", "Shoot"):
            cmd = dict(base)
            cmd[key] = True
            with self.assertRaises(protocol.ForbiddenKeyError):
                protocol.validate_command_fields(cmd)
        nested = dict(base)
        nested["pan"] = {"Fire": 1}
        with self.assertRaises(protocol.ForbiddenKeyError):
            protocol.validate_command_fields(nested)
        listed = dict(base)
        listed["flaps"] = [{"trigger": True}]
        with self.assertRaises(protocol.ForbiddenKeyError):
            protocol.validate_command_fields(listed)

    def test_missing_extra_and_bad_types(self):
        base = protocol.build_command_json(0, TOKEN, "manual")
        for field in sorted(protocol.CORE_COMMAND_FIELDS):
            cmd = dict(base)
            del cmd[field]
            with self.assertRaises(protocol.FieldValidationError):
                protocol.validate_command_fields(cmd)
        extra = dict(base, extra=1)
        with self.assertRaises(protocol.FieldValidationError):
            protocol.validate_command_fields(extra)
        for field, value in (
            ("seq", -1),
            ("seq", True),
            ("seq", 2**32),
            ("token", "ABCDEF0123456789"),
            ("token", "short"),
            ("mode", "auto"),
            ("pan", 81),
            ("tilt", -11),
            ("tilt", 21),
            ("flaps", "half"),
            ("hb", 1),
            ("v", 2),
            ("v", True),
        ):
            cmd = dict(base)
            cmd[field] = value
            with self.assertRaises(protocol.FieldValidationError, msg=field):
                protocol.validate_command_fields(cmd)
        for bad_float in (float("inf"), float("nan")):
            cmd = dict(base, pan=bad_float)
            with self.assertRaises(protocol.FieldValidationError):
                protocol.validate_command_fields(cmd)

    def test_generate_token_format(self):
        token = protocol.generate_token()
        self.assertRegex(token, r"^[0-9a-f]{16}$")
        self.assertEqual(protocol.validate_token(token), token)


class ReceiverTests(unittest.TestCase):
    def test_token_mismatch_and_sequence_rules(self):
        rx = protocol.CommandReceiver(TOKEN)
        good = protocol.build_command(0, TOKEN, "manual")
        self.assertEqual(rx.accept(good)["seq"], 0)
        with self.assertRaises(protocol.SequenceError):
            rx.accept(good)
        self.assertEqual(rx.rejected, 1)
        bad_token = protocol.build_command(1, "ffffffffffffffff", "manual")
        with self.assertRaises(protocol.TokenMismatchError):
            rx.accept(bad_token)
        self.assertEqual(rx.accept(protocol.build_command(1, TOKEN, "manual"))["seq"], 1)

    def test_sequence_wrap_and_window(self):
        self.assertTrue(protocol.is_newer_seq(0, 0xFFFFFFFF))
        self.assertFalse(protocol.is_newer_seq(0, 0))
        self.assertTrue(protocol.is_newer_seq(10, 9))
        self.assertFalse(protocol.is_newer_seq(9, 10))
        self.assertEqual(protocol.next_seq(0xFFFFFFFF), 0)
        rx = protocol.CommandReceiver(TOKEN)
        rx.accept(protocol.build_command(0xFFFFFFFE, TOKEN, "manual"))
        rx.accept(protocol.build_command(0xFFFFFFFF, TOKEN, "manual"))
        self.assertEqual(rx.accept(protocol.build_command(0, TOKEN, "manual"))["seq"], 0)


class TelemetryTests(unittest.TestCase):
    def test_telemetry_roundtrip_allows_status_keys(self):
        frame = protocol.build_telemetry(
            {"state": "ARMED", "arm": True, "estop": False, "trigger": False}
        )
        parsed = protocol.parse_telemetry(frame)
        self.assertEqual(parsed["state"], "ARMED")
        self.assertTrue(parsed["arm"])

    def test_bad_telemetry_rejected(self):
        with self.assertRaises(protocol.TelemetryError):
            protocol.parse_telemetry(b"garbage")
        with self.assertRaises(protocol.TelemetryError):
            protocol.parse_telemetry(protocol.encode_frame(b"[1,2,3]"))
        with self.assertRaises(protocol.TelemetryError):
            protocol.build_telemetry(["not", "mapping"])  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
