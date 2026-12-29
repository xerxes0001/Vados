#!/usr/bin/env python3
"""Render OVIS-1 stationary gallery images from actual CAD geometry.

Run from repo root:
    PYTHONPATH=cad:tools python3 cad/gallery.py [--only name1,name2]

All images are CPU software-rendered from OVIS-1 CAD tessellations/STLs
(no stock/service imagery). They are visualisations of CAD envelopes, not
photographs of a physical build.
"""
from __future__ import annotations

import argparse
from dataclasses import replace
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT / "cad", ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import params as P  # noqa: E402
import assembly as A  # noqa: E402
import refs as R  # noqa: E402
import render_lib as RL  # noqa: E402

OUT = ROOT / "docs" / "gallery"
OUT.mkdir(parents=True, exist_ok=True)

BG = dict(top="#0a1220", bottom="#16243a", glow="#2b4d72",
          glow_center=(0.5, 0.42), glow_radius=0.85, vignette=0.35, dots=False)

REF_COLORS = {
    "servo": "#2a5f8f", "bearing": "#a7b2bd", "ballast": "#7c8794",
    "electronics": "#1f7d63", "camera": "#1c2028", "led": "#ffcf5a",
    "launcher_motor": "#b85c38", "flywheel": "#d08a2e",
    "guide": "#b4bdc6", "trim_ballast": "#9aa4ae",
}


def ref_color(r):
    if r.category == "servo":
        return "#3b74a8" if "sg90" in r.name else "#244f78"
    return REF_COLORS.get(r.category, "#8c96a0")


def meshes_parts(parts, tol=0.55, ang=0.68):
    return [RL.mesh_from_shape(p.shape, p.color, name=p.name, tol=tol, ang=ang) for p in parts]


def meshes_refs(refs, include_dummy=False, ghost_launcher=True, exclude=()):
    out = []
    for r in refs:
        if r.name in exclude:
            continue
        if not include_dummy and r.category == "rig_dummy":
            continue
        if r.category == "trim_ballast":
            continue
        kw = {}
        if r.category == "launcher_motor":
            kw = dict(ghost=bool(ghost_launcher), alpha=0.72 if ghost_launcher else 1.0)
        elif r.category == "flywheel":
            kw = dict(ghost=bool(ghost_launcher), alpha=0.62 if ghost_launcher else 1.0)
        out.append(RL.mesh_from_shape(r.shape, ref_color(r), name=r.name, tol=0.75, ang=0.85, **kw))
    return out


def wrap_text(text, width=112):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def title(img, text, sub=None, color=(238, 243, 248)):
    d = ImageDraw.Draw(img)
    RL.draw_text(d, (34, 24), text, size=32, fill=color, bold=True, stroke=2, stroke_fill=(5, 9, 16))
    if sub:
        for i, line in enumerate(wrap_text(sub, 118)[:2]):
            RL.draw_text(d, (36, 66 + i * 21), line, size=16, fill=(154, 180, 204), stroke=1, stroke_fill=(5, 9, 16))
    RL.draw_text(d, (img.width - 30, img.height - 22),
                 "OVIS-1 · CAD source render (not a physical photo)",
                 size=14, fill=(120, 145, 168), anchor="rs")
    return img


def render(name, objects, az, el, title_text, sub=None, width=1100, height=850,
           ss=2, shadow=True, zoom=1.0, bg=None):
    t0 = time.time()
    box_px = (32, 114 if sub else 90, width - 32, height - 42)
    img, _ = RL.render_scene(objects, width, height, az, el, ss=ss,
                             shadow=shadow, zoom=zoom, bg=bg or BG, box_px=box_px)
    img = title(img, title_text, sub)
    path = OUT / name
    img.save(path, optimize=True)
    print(f"{name}: {width}x{height} {time.time()-t0:.1f}s", flush=True)
    return img


def selected_refs(refs, names):
    nameset = set(names)
    return [r for r in refs if r.name in nameset]


def main(only=None):
    t0 = time.time()
    want = None if not only else {s.strip() for s in only.split(",") if s.strip()}

    def need(*names):
        return want is None or any(n in want for n in names)

    stat_closed = A.placed_stationary_parts(False, 0.0)
    stat_open = A.placed_stationary_parts(True, 0.0)
    closed_meshes = meshes_parts(stat_closed)
    open_meshes = meshes_parts(stat_open)
    by_name_closed = {m.name: m for m in closed_meshes}
    by_name_open = {m.name: m for m in open_meshes}
    refs = R.stationary_refs()
    refs_open = R.stationary_refs(opened=True)
    face_names = ["camera_module_ov2640", "camera_lens_tube", "ws2812_ring"]
    mech_cats = ("launcher_motor", "flywheel")
    mech_names = [r.name for r in refs_open if r.category in mech_cats or r.name.startswith(
        ("feed_sg90_", "slide_sg90_", "tilt_mg996r", "tilt_608zz_left"))]
    face_meshes = meshes_refs(selected_refs(refs, face_names), ghost_launcher=False)
    mech_meshes_open = meshes_refs(selected_refs(refs_open, mech_names), ghost_launcher=True)

    # 1. Backside reference-style view: closed, rear petal squarely centred (270 deg).
    if need("reference_rear.png", "reference_rear"):
        render("reference_rear.png", closed_meshes, 180, 7,
               "OVIS-1 · rear reference view (shields closed)",
               "Low egg body on three black PETG legs · three white shield petals with the rear petal centred at 270° · compact stationary tripod, no walking base or tall drum",
               zoom=1.08)

    # 2. Hero: shields and both 6 mm BB pods slid fully outboard; wheels ghosted.
    if need("hero.png", "hero"):
        render("hero.png", open_meshes + mech_meshes_open, 206, 15,
               "OVIS-1 · stationary tripod sentry pod",
               "Three white petals + black legs, no walking base · side shields and pod modules slide fully outboard on T-rails (52 mm/side; open width 269 mm) · twin 6 mm BB pods shown with ghost wheels · CAD planning only",
               zoom=0.88)

    # 3. Front elevation, closed.
    if need("front.png", "front"):
        render("front.png", closed_meshes + face_meshes, 0, 7,
               "Front elevation · shields closed",
               "Twin vertical eye slits: camera right, WS2812 ring left · closed curved shields cover the stowed pods · stationary tripod on three white petals",
               height=900)

    # 4. Open front three-quarter service pose.
    if need("open_front.png", "open_front"):
        render("open_front.png", open_meshes + face_meshes + mech_meshes_open, 24, 14,
               "Open shields · dual pods slid outboard",
               "Lateral T-rail slide, 52 mm travel per side · twin side 6 mm BB pods and guards clear the shell · ghost = four 5 V launcher motors and four Ø26×9 flywheels",
               zoom=0.88)

    # 5. Right side, closed.
    if need("side_right.png", "side_right"):
        render("side_right.png", closed_meshes, 84, 8,
               "Right side · shield closed",
               "Curved white shield covers the stowed side pod bay · three black legs under white shield petals · powered waist pan kept inside the hidden hub + flush bottom cap (no visible tray/deck)",
               height=900, zoom=1.03)

    # 6. Rear three-quarter, closed.
    if need("rear_iso.png", "rear_iso"):
        render("rear_iso.png", closed_meshes, 212, 16,
               "Rear three-quarter · shields closed",
               "Rear petal centred at 270° · rear service seam · three-petal stationary tripod with low pan base; no walking mechanism")

    # 7. Top/plan, open.
    if need("top.png", "top"):
        render("top.png", open_meshes, 18, 78,
               "Top / plan view · shields and pods open",
               "Both side shields and pods slid 52 mm outboard on fixed cradle T-rails (11 mm open rail overlap) · three petals at 30°/150°/270° · hidden tripod hub + flush bottom cap inside the petals (no visible base deck)")

    # 8. Twin pod mechanical detail (shell/legs/petals/base hidden).
    if need("twin_pods.png", "twin_pods"):
        keep_prefixes = ("cradle", "tilt_yoke", "camera_mount", "shield_", "pod_", "slide_crank_", "turntable")
        detail = [by_name_open[n] for n in by_name_open if n.startswith(keep_prefixes)]
        detail_refs = meshes_refs(selected_refs(refs_open, mech_names + [
            "pan_mg996r", "camera_module_ov2640", "camera_lens_tube", "ws2812_ring"]), ghost_launcher=False)
        render("twin_pods.png", detail + detail_refs, 28, 18,
               "Twin 6 mm BB pods · lateral slide modules open",
               "Two separate pods at X±34 mm closed, each on a T-rail shoe with shield and guard · one SG90 feed per pod (parallel ch2) + one SG90 slide per side (ch3/ch4) · four 5 V motors/four Ø26×9 flywheels · 6 mm plastic BBs only",
               height=900, zoom=0.92)

    # 9. Exploded stationary assembly (printed parts only).
    if need("exploded.png", "exploded"):
        offsets = {
            "hub_bottom_cap": (0, 0, -30),
            "leg_stationary_front_right": (28, 26, -8),
            "leg_stationary_front_left": (-28, 26, -8),
            "leg_stationary_rear": (0, -34, -8),
            "petal_front_right": (44, 38, 8),
            "petal_front_left": (-44, 38, 8),
            "petal_rear": (0, -52, 8),
            "tripod_hub": (0, 0, 4),
            "turntable": (0, 0, 44),
            "tilt_yoke": (0, 0, 76),
            "cradle": (0, 0, 110),
            "camera_mount": (0, 0, 140),
            "shield_right": (82, 0, 150),
            "pod_module_right": (62, 0, 140),
            "pod_guard_cover_right": (92, 0, 136),
            "pod_feed_pusher_right": (40, 0, 178),
            "pod_feed_crank_right": (40, -18, 178),
            "slide_crank_right": (62, -30, 174),
            "shell_left": (-68, 0, 116),
            "shell_right": (68, 0, 116),
        }
        exploded = []
        for n, m in by_name_closed.items():
            base = n[:-6] if n.endswith("_right") and n.replace("_right", "_left") in by_name_closed and n.startswith(("shield", "pod_module", "pod_guard")) else n
            off = offsets.get(n, offsets.get(base, (0, 0, 0)))
            if n.startswith("shell_"):
                off = (-68, 0, 116) if n == "shell_left" else (68, 0, 116)
            exploded.append(m.translated(off))
        render("exploded.png", exploded, 28, 18,
               "Exploded stationary assembly (printed parts)",
               "Hidden tripod hub + removable flush bottom cap (replaces tray/deck/pan mounts), overhead pan-ear clamp bars, wall electronics bay, turntable with shell-lug/yoke platform, tilt yoke/cradle, lateral slide pods + curved shields, three petals + three legs, two shell halves · no walking base",
               width=1200, height=950)

    # 10. Printable parts contact sheet from actual exported STL files.
    if need("parts.png", "parts"):
        all_parts = A.all_printable_parts()
        cols = 6
        rows = max(4, (len(all_parts) + cols - 1) // cols)
        tile_w, tile_h = 260, 220
        top_margin = 46
        sheet = Image.new("RGB", (cols * tile_w, rows * tile_h + top_margin), (12, 20, 33))
        d = ImageDraw.Draw(sheet)
        for idx, (name, part) in enumerate(sorted(all_parts.items())):
            stl_path = ROOT / "cad" / "exports" / "stl" / f"{name}.stl"
            if stl_path.exists():
                mesh = RL.mesh_from_stl(stl_path, part.color, name=name)
            else:
                mesh = RL.mesh_from_shape(part.shape, part.color, name=name, tol=0.55, ang=0.7)
            img, _ = RL.render_scene([mesh], tile_w, tile_h - 34, 32, 24, ss=1,
                                     shadow=True, bg=dict(top="#0e1828", bottom="#15243a", vignette=0.25))
            r, c = divmod(idx, cols)
            x0, y0 = c * tile_w, r * tile_h + top_margin
            sheet.paste(img, (x0, y0))
            label = name if len(name) <= 23 else name[:22] + "…"
            RL.draw_text(d, (x0 + 8, y0 + tile_h - 27), label, size=14, fill=(232, 238, 245), bold=True)
            q = "test/opt" if part.print_only and part.qty == 0 else f"{part.qty}×"
            RL.draw_text(d, (x0 + 8, y0 + tile_h - 13), f"{part.material} · {q}", size=11, fill=(144, 174, 198))
        RL.draw_text(d, (16, 12),
                     f"OVIS-1 printable STL set ({len(all_parts)} unique bodies; bed-normalised, watertight)",
                     size=22, fill=(238, 243, 248), bold=True, stroke=2, stroke_fill=(5, 9, 16))
        sheet.save(OUT / "parts.png", optimize=True)
        print(f"parts.png: {sheet.width}x{sheet.height}", flush=True)

    print(f"gallery complete in {time.time()-t0:.1f}s -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None, help="comma-separated image names to render")
    args = ap.parse_args()
    main(args.only)
