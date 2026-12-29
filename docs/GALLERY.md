# OVIS-1 gallery — stationary tripod CAD renders

All images in `docs/gallery/` are **CPU software renders of CAD geometry/envelopes**
from `cad/gallery.py`, not photographs of a physical build. Nothing has been
printed, wired or fired. Projectiles are **6 mm plastic airsoft BBs only**;
ANSI Z87.1/EN166 eye protection, a controlled backstop and fixed wheel
guards/enclosures are mandatory; never aim at people, eyes or pets; no
metal/steel/glass BBs or other projectiles; **no velocity/Joule claims**.

The old mobile-base/walking/rig images were removed from the gallery; current
images show only the stationary tripod with three leg shield petals and lateral
rail-slide side shields/pods.

## Current images

| Image | What it shows |
|---|---|
| [`reference_rear.png`](gallery/reference_rear.png) | **Closed backside view matching the reference silhouette:** low white egg body on three black legs covered by white shield petals; rear petal centred at 270°; closed lateral shields; hidden hub/cap base (no tray, deck, pan block or tall drum) |
| [`hero.png`](gallery/hero.png) | Three-quarter rear hero view with lateral shields/pods slid fully outboard (open width 268.87 mm) |
| [`open_front.png`](gallery/open_front.png) | Front view with both side shields/pods open outboard, showing twin eye slits and side pod bays |
| [`front.png`](gallery/front.png) | Closed front view |
| [`side_right.png`](gallery/side_right.png) | Right side profile; closed shields and tripod leg/petal silhouette |
| [`rear_iso.png`](gallery/rear_iso.png) | Rear isometric view; rear petal 270°, low tripod stand and rear shell seam |
| [`top.png`](gallery/top.png) | Top view showing lateral T-rail slide travel and twin pods/shields |
| [`twin_pods.png`](gallery/twin_pods.png) | Close-up of the two 6 mm BB pods, flywheel bays/guards, feed SG90s/cranks and slide yokes |
| [`exploded.png`](gallery/exploded.png) | Exploded assembly view: shell, hidden hub → bottom cap → legs/petals → turntable → yoke/cradle, shields, pods, drive parts and references |
| [`parts.png`](gallery/parts.png) | Printable-part array (24 unique bodies: 21 installed bodies = 26 installed prints + 3 print-only/optional; rendered from STL set) |

## Mechanism animation

[`gallery/mechanism_simulation.html`](gallery/mechanism_simulation.html) —
33-frame CAD animation (also as
[`mechanism_simulation.gif`](gallery/mechanism_simulation.gif), 1.4 MB, and
[`mechanism_simulation.webp`](gallery/mechanism_simulation.webp), 0.55 MB):

1. closed, shields covering the side barrel pods;
2. each side SG90 turns a 26 mm crank in the pod-top Scotch-yoke slot, sliding
   the barrel pod + shield module **+52 mm outboard per side** on the fixed
   T-rail (11 mm rail overlap remains open);
3. fully open (268.9 mm width), twin 6 mm BB barrels pointing forward;
4. powered waist MG996R pans the turntable + shell + pods + shields **+80° to
   −80°** while the hub, cap, legs and three petals stay fixed;
5. reverse slide closes the pods/shields.

It is a kinematic CAD render, not a physical/dynamic test: no BB has dropped,
no servo has moved, nothing has been fired. Launcher motors/flywheels are drawn
opaque so shield occlusion stays correct.

Render it with:
`PYTHONPATH=cad:tools python3 cad/mechanism_sim.py`

Reference input and notes: [`docs/REFERENCE.md`](REFERENCE.md) and
[`docs/reference/reference_photo.jpg`](reference/reference_photo.jpg).

## Notes and limits

- `reference_rear.png` is a CAD envelope view with the closed shields offset
  from the shell at 4.5/7.0 mm; side-bay gaps visible in the rear view are
  modeled clearances, not a physical seam fit. The purpose is silhouette/reference
  comparison, not a claim of finished surface quality.
- CAD renders show the **30.1 mm ballast-free COM/support margin** and low
  240 mm height planning geometry; they are not proof of print strength, balance, MG996R
  clone fit, wiring clearances, servo motion or launcher performance.
- Render all or selected views with:
  `PYTHONPATH=cad:tools python3 cad/gallery.py --only reference_rear.png`
  (or omit `--only` to render the full current set).
- Old walking/rig gallery files are intentionally deleted; if an old render is
  referenced outside this repository it does not describe the current design.
