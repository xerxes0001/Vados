#!/usr/bin/env python3
"""Animated CAD mechanism simulation: shield/barrel pods slide out, waist pans.

Renders with the same CPU software renderer as cad/gallery.py (no browser/GPU).
Outputs in docs/gallery/:
  mechanism_simulation.gif   (1.4 MB, universal)
  mechanism_simulation.webp  (smaller, modern browsers)
  mechanism_simulation.html  (simple viewer page)

Run:
  PYTHONPATH=cad:tools python3 cad/mechanism_sim.py

CAD planning geometry only: no physical print, powered or firing test.
"""
from __future__ import annotations

import os
import pickle
import sys
import tempfile
import time
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / "cad", ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from PIL import Image, ImageDraw  # noqa: E402

import assembly as A  # noqa: E402
import gallery as G  # noqa: E402
import params as P  # noqa: E402
import parts_stationary as S  # noqa: E402
import refs as R  # noqa: E402
import render_lib as RL  # noqa: E402

OUT = ROOT / "docs" / "gallery"
WORK = Path(os.environ.get("OVIS_ANIM_WORK",
                           str(Path(tempfile.gettempdir()) / "ovis1_mechanism_anim")))
FRAMES = WORK / "anim_frames"
FRAMES.mkdir(parents=True, exist_ok=True)
MESH_CACHE = WORK / "anim_meshes.pkl"

W, H = 900, 680
AZ, EL, ZOOM = 24.0, 15.0, 0.80
SS = 1

SLIDE_PARTS = ("shield_left", "shield_right", "pod_module_left", "pod_module_right",
               "pod_guard_cover_left", "pod_guard_cover_right",
               "pod_feed_pusher_left", "pod_feed_pusher_right",
               "pod_feed_crank_left", "pod_feed_crank_right")
SLIDE_REFS_A = ("launcher_motor_", "flywheel_", "feed_sg90_")
FIXED_REFS = ("pan_mg996r", "pca9685", "esp32_s3_cam_board", "74ahct125_level_shifter",
              "buck_5v_3v3", "dual_flywheel_motor_driver")


def is_fixed_part(name: str) -> bool:
    return name in ("tripod_hub", "hub_bottom_cap") or name.startswith(
        ("leg_stationary_", "petal_"))


def is_fixed_ref(name: str) -> bool:
    return name in FIXED_REFS


def main():
    t0 = time.time()
    if MESH_CACHE.exists():
        part_meshes, ref_meshes = pickle.loads(MESH_CACHE.read_bytes())
        print("loaded cached meshes", flush=True)
    else:
        print("building closed-pose meshes...", flush=True)
        parts = A.placed_stationary_parts(False, 0.0)
        refs = R.stationary_refs()
        part_meshes = G.meshes_parts(parts, tol=0.75, ang=0.82)
        ref_meshes = G.meshes_refs(refs, ghost_launcher=True)
        MESH_CACHE.write_bytes(pickle.dumps((part_meshes, ref_meshes)))
        print(f"meshes: {len(part_meshes)} parts, {len(ref_meshes)} refs "
              f"in {time.time() - t0:.1f}s", flush=True)
    # Render launcher motors/flywheels opaque: ghost transparency breaks depth
    # order over the white shields (orange barrels draw through closed shields).
    ref_meshes = [replace(m, alpha=1.0, ghost=False)
                  if m.name.startswith(("launcher_motor_", "flywheel_")) else m
                  for m in ref_meshes]

    # Cache posed slide cranks (world frame) by (side, offset).
    crank_cache = {}

    def crank_mesh(side, offset):
        key = (side, round(float(offset), 2))
        if key not in crank_cache:
            sh = S.slide_crank_at(side, offset).translate((0.0, 0.0, P.BODY_Z_SHIFT))
            crank_cache[key] = RL.mesh_from_shape(sh, A.COLORS["dark"],
                                                  name=f"slide_crank_{side}",
                                                  tol=0.7, ang=0.8)
        return crank_cache[key]

    # Frame plan: (phase, slide_offset_mm_per_side, pan_deg)
    plan = []
    plan += [("closed", 0.0, 0.0), ("closed", 0.0, 0.0)]
    for off in (9.0, 18.0, 27.0, 36.0, 45.0, 52.0):
        plan.append(("open", off, 0.0))
    plan.append(("openhold", 52.0, 0.0))
    for deg in (16.0, 32.0, 48.0, 64.0, 80.0):
        plan.append(("pan", 52.0, deg))
    for deg in (64.0, 48.0, 32.0, 16.0, 0.0, -16.0, -32.0, -48.0, -64.0, -80.0):
        plan.append(("pan", 52.0, deg))
    for deg in (-64.0, -32.0, 0.0):
        plan.append(("pancenter", 52.0, deg))
    for off in (45.0, 36.0, 27.0, 18.0, 9.0, 0.0):
        plan.append(("close", off, 0.0))

    for old in FRAMES.glob("frame_*.png"):
        old.unlink()

    def wrap(text, width=106):
        words, lines, cur = text.split(), [], ""
        for w in words:
            if cur and len(cur) + 1 + len(w) > width:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        if cur:
            lines.append(cur)
        return lines

    def caption(phase, off, pan):
        if phase == "closed":
            return ("OVIS-1 · mechanism simulation — 1 · closed",
                    "Shields cover the side barrel pods (closed width 164.9 mm). Fixed hub + cap + legs + three petals do not move.")
        if phase == "open":
            return ("OVIS-1 · mechanism simulation — 2 · shields + barrel pods slide out",
                    f"Each side SG90 turns a 26 mm crank in a pod-top Scotch-yoke slot: {off:.0f} of 52 mm outboard per side on the fixed T-rail.")
        if phase == "openhold":
            return ("OVIS-1 · mechanism simulation — 3 · fully open",
                    "Barrel pods + shields are +52 mm outboard per side (open width 268.9 mm; 11 mm rail overlap remains). Twin 6 mm BB barrels point forward.")
        if phase in ("pan", "pancenter"):
            return ("OVIS-1 · mechanism simulation — 4 · waist pan rotation",
                    f"Powered MG996R turns the turntable + shell + barrel pods + shields together: pan {pan:+.0f}° (range ±80°). Hub, cap, legs, petals stay fixed.")
        return ("OVIS-1 · mechanism simulation — 5 · closing",
                f"Scotch-yoke cranks pull both shield/barrel-pod modules back in: {off:.0f} mm travel remaining on each T-rail.")

    frames_imgs = []
    for i, (phase, off, pan) in enumerate(plan):
        t1 = time.time()
        objs = []
        for m in part_meshes:
            name = m.name
            if name.startswith("slide_crank_"):
                side = "right" if name.endswith("right") else "left"
                mm = crank_mesh(side, off)
            else:
                mm = m
                if name in SLIDE_PARTS or name.startswith(("shield_", "pod_")):
                    dx = off if name.endswith("right") else -off
                    if name in SLIDE_PARTS:
                        mm = m.translated((dx, 0.0, 0.0))
            if not is_fixed_part(name) and abs(pan) > 1e-9:
                mm = mm.rotated_z(pan)
            objs.append(mm)
        for m in ref_meshes:
            name = m.name
            mm = m
            if name.startswith(SLIDE_REFS_A):
                side = "right" if name.endswith("right") or "_right_" in name else "left"
                dx = off if side == "right" else -off
                mm = m.translated((dx, 0.0, 0.0))
            if not is_fixed_ref(name) and abs(pan) > 1e-9:
                mm = mm.rotated_z(pan)
            objs.append(mm)

        box = (32, 112, W - 32, H - 40)
        img, _ = RL.render_scene(objs, W, H, AZ, EL, ss=SS, shadow=True, zoom=ZOOM,
                                 bg=G.BG, box_px=box)
        d = ImageDraw.Draw(img)
        ttl, sub = caption(phase, off, pan)
        RL.draw_text(d, (34, 22), ttl, size=25, fill=(238, 243, 248), bold=True,
                     stroke=2, stroke_fill=(5, 9, 16))
        for j, line in enumerate(wrap(sub, 104)[:2]):
            RL.draw_text(d, (36, 60 + j * 20), line, size=15, fill=(154, 180, 204),
                         stroke=1, stroke_fill=(5, 9, 16))
        RL.draw_text(d, (34, H - 52),
                     f"slide +{off:.0f} mm/side   ·   waist pan {pan:+.0f}°",
                     size=16, fill=(255, 196, 84), bold=True,
                     stroke=1, stroke_fill=(5, 9, 16))
        RL.draw_text(d, (W - 30, H - 22),
                     "OVIS-1 · CAD source render (planning geometry, no physical test)",
                     size=13, fill=(120, 145, 168), anchor="rs")
        d.rectangle([34, H - 30, W - 34, H - 27], fill=(30, 48, 70))
        frac = (i + 1) / len(plan)
        d.rectangle([34, H - 30, 34 + int((W - 68) * frac), H - 27], fill=(255, 196, 84))
        img.save(FRAMES / f"frame_{i:03d}.png")
        frames_imgs.append(img)
        print(f"frame {i + 1}/{len(plan)} {phase} off={off:.0f} pan={pan:+.0f} "
              f"{time.time() - t1:.2f}s", flush=True)

    durations = ([750, 750] + [130] * 6 + [1100] + [160] * 5 + [150] * 10
                 + [150] * 3 + [130] * 6)
    assert len(durations) == len(plan)

    gif_frames = [im.convert("P", palette=Image.ADAPTIVE, colors=128) for im in frames_imgs]
    gif_path = OUT / "mechanism_simulation.gif"
    gif_frames[0].save(gif_path, save_all=True, append_images=gif_frames[1:],
                       duration=durations, loop=0, optimize=True)
    webp_path = OUT / "mechanism_simulation.webp"
    frames_imgs[0].save(webp_path, save_all=True, append_images=frames_imgs[1:],
                        duration=durations, loop=0, quality=82, method=4)
    print(f"GIF {gif_path.name}: {gif_path.stat().st_size / 1e6:.2f} MB; "
          f"WebP {webp_path.stat().st_size / 1e6:.2f} MB; total {time.time() - t0:.1f}s",
          flush=True)

    html = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>OVIS-1 mechanism simulation</title>
<style>
 body{margin:0;background:#0a1220;color:#dbe7f3;font-family:system-ui,sans-serif;text-align:center}
 h1{font-size:1.05rem;margin:14px 10px 4px;font-weight:600}
 p{font-size:.82rem;color:#9db3c8;margin:4px 12px}
 img{max-width:100%;height:auto;display:block;margin:8px auto}
 .wrap{max-width:960px;margin:0 auto;padding:0 8px 24px}
</style></head><body><div class="wrap">
<h1>OVIS-1 · shields + barrel pods out, then waist rotation (CAD simulation)</h1>
<p>Step 1 closed → steps 2–3 lateral T-rail slide +52 mm/side (SG90 crank → Scotch yoke, barrel pods + shields outboard) → step 4 waist pan ±80° (turntable + shell + barrel pods + shields turn; hub/cap/legs/petals fixed) → step 5 close.</p>
<p>Rendered from the current CadQuery geometry; planning only — nothing has been printed, powered or fired. 6 mm plastic airsoft BBs only; eye protection and backstop required.</p>
<img src="mechanism_simulation.gif" alt="OVIS-1 mechanism simulation animation" width="900" height="680">
<p><a href="mechanism_simulation.gif" style="color:#ffc454">Open GIF</a> · <a href="mechanism_simulation.webp" style="color:#ffc454">Open WebP</a></p>
</div></body></html>
"""
    (OUT / "mechanism_simulation.html").write_text(html)
    print("wrote html", flush=True)


if __name__ == "__main__":
    main()
