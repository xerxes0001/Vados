"""CLI for OVIS-1 camera FOV / camera-to-blaster calibration files.

Examples::

    python3 -m ovis.calibrate init --file cal.json --hfov 62 --vfov 48
    python3 -m ovis.calibrate show --file cal.json
    python3 -m ovis.calibrate set --file cal.json --pan-offset -1.5 --tilt-offset 0.8
    python3 -m ovis.calibrate map --file cal.json --pixel 400 200
    python3 -m ovis.calibrate map --file cal.json --angles 5 -2
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from .calibration import (
    Calibration,
    CalibrationError,
    load_calibration,
    save_calibration,
)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ovis-calibrate",
        description="OVIS-1 camera FOV and camera-to-blaster calibration tool",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="create a new calibration file")
    p_init.add_argument("--file", required=True, help="calibration JSON path")
    p_init.add_argument("--hfov", type=float, default=62.0)
    p_init.add_argument("--vfov", type=float, default=48.0)
    p_init.add_argument("--pan-offset", type=float, default=0.0)
    p_init.add_argument("--tilt-offset", type=float, default=0.0)
    p_init.add_argument("--width", type=int, default=640)
    p_init.add_argument("--height", type=int, default=480)
    p_init.add_argument("--notes", default="")

    p_show = sub.add_parser("show", help="print a calibration file")
    p_show.add_argument("--file", required=True)

    p_set = sub.add_parser("set", help="update one or more calibration fields")
    p_set.add_argument("--file", required=True)
    p_set.add_argument("--hfov", type=float)
    p_set.add_argument("--vfov", type=float)
    p_set.add_argument("--pan-offset", type=float)
    p_set.add_argument("--tilt-offset", type=float)
    p_set.add_argument("--width", type=int)
    p_set.add_argument("--height", type=int)
    p_set.add_argument("--notes")

    p_map = sub.add_parser("map", help="pixel <-> angle mapping helper")
    p_map.add_argument("--file", required=True)
    p_map.add_argument("--pixel", nargs=2, type=float, metavar=("PX", "PY"))
    p_map.add_argument("--angles", nargs=2, type=float, metavar=("PAN", "TILT"),
                       help="relative angles -> pixel (instead of --pixel)")
    p_map.add_argument("--camera-pan", type=float, default=0.0)
    p_map.add_argument("--camera-tilt", type=float, default=0.0)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            cal = Calibration(
                hfov_deg=args.hfov,
                vfov_deg=args.vfov,
                camera_to_blaster_pan_deg=args.pan_offset,
                camera_to_blaster_tilt_deg=args.tilt_offset,
                frame_width=args.width,
                frame_height=args.height,
                notes=args.notes,
            )
            path = save_calibration(cal, args.file)
            print(json.dumps({"saved": str(path), "calibration": cal.to_dict()},
                             sort_keys=True))
            return 0
        if args.command == "show":
            cal = load_calibration(args.file)
            print(json.dumps(cal.to_dict(), indent=2, sort_keys=True))
            return 0
        if args.command == "set":
            cal = load_calibration(args.file)
            changes = {}
            if args.hfov is not None:
                changes["hfov_deg"] = args.hfov
            if args.vfov is not None:
                changes["vfov_deg"] = args.vfov
            if args.pan_offset is not None:
                changes["camera_to_blaster_pan_deg"] = args.pan_offset
            if args.tilt_offset is not None:
                changes["camera_to_blaster_tilt_deg"] = args.tilt_offset
            if args.width is not None:
                changes["frame_width"] = args.width
            if args.height is not None:
                changes["frame_height"] = args.height
            if args.notes is not None:
                changes["notes"] = args.notes
            cal = cal.with_updates(**changes)
            path = save_calibration(cal, args.file)
            print(json.dumps({"saved": str(path), "calibration": cal.to_dict()},
                             sort_keys=True))
            return 0
        if args.command == "map":
            if (args.pixel is None) == (args.angles is None):
                parser.error("provide exactly one of --pixel PX PY or --angles PAN TILT")
            cal = load_calibration(args.file)
            if args.pixel is not None:
                px, py = args.pixel
                rel_pan, rel_tilt = cal.pixel_to_relative_angles(px, py)
                blaster_pan, blaster_tilt = cal.pixel_to_blaster_angles(
                    px, py, args.camera_pan, args.camera_tilt
                )
                print(json.dumps({
                    "pixel": [px, py],
                    "camera_pan_deg": args.camera_pan,
                    "camera_tilt_deg": args.camera_tilt,
                    "relative_pan_deg": rel_pan,
                    "relative_tilt_deg": rel_tilt,
                    "blaster_pan_deg": blaster_pan,
                    "blaster_tilt_deg": blaster_tilt,
                }, sort_keys=True))
            else:
                pan, tilt = args.angles
                px, py = cal.relative_angles_to_pixel(pan, tilt)
                print(json.dumps({
                    "relative_pan_deg": pan,
                    "relative_tilt_deg": tilt,
                    "pixel": [px, py],
                }, sort_keys=True))
            return 0
    except CalibrationError as exc:
        print(f"calibration error: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
