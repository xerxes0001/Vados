# OVIS-1 reference study

![Backside reference photo](reference/reference_photo.jpg)

## What the reference shows

The supplied reference is the **backside** of a low white robot:
- smooth white egg/ovoid body, slightly flattened at the lower rear;
- three black legs emerging low under the body;
- each leg is covered by a **white elongated shield-like petal**;
- seen from the back, one petal is **centred at 270°** (straight behind), with
  the other two petals at 30° and 150°;
- no tall base drum, exposed mobile-base mechanism, hips, guide rods or large
  side hinge assemblies are visible;
- the silhouette is compact and low: body height is roughly similar to the
  ground-to-shoulder depth.

## How this revision maps to the reference

| Reference feature | OVIS-1 stationary CAD implementation |
|---|---|
| Low white ovoid body | White PLA+ shell halves, nominal 150 × 140 × 170 mm, world Z70–240; finished bbox ~131.8 × 129.7 × 170 mm with side bays/service aperture |
| Backside smooth silhouette | Rear shell seam; no front apron or tall base; rear petal centred at 270° |
| Three black legs | Black PETG `leg_stationary` qty 3 at 30°/150°/270°, 5.4 mm roots bolted radially to the hidden hub pads (2× M3×10 each) to rounded feet on an r65 mm circle |
| Three white leg petals | White PLA+ `petal` qty 3, same angles, lofted annular-sector shells world Z1–87, covering upper leg roots |
| No old mobile base / hidden base | No tray, deck, pan block, drum, plug or floor ballast plate. A compact fixed `tripod_hub` (Ø86 mm, world Z3–68) + flush `hub_bottom_cap` (world Z0–3) enclose the vertical pan MG996R and wall-mounted electronics; the hub sits 26.25–34.4 mm inside the petal screen and is hidden behind the three petals |
| Side pod covers / shields | Two white lateral shield panels world Z88–214 that cover the side pod bays and **translate fully outboard 52 mm on T-rails** with their barrel pods; no hinges |
| Ease of visual match | Reference is the backside; `docs/gallery/reference_rear.png` renders the closed rear view from CAD, and `hero.png` shows the open lateral shields/pods |

The reference does not show internal launcher geometry. The twin 6 mm BB
barrel pods, four flywheels/motors, feed SG90s and slide drives are functional
engineering additions, not claims about hidden reference internals. Renders
are CAD envelopes, not photographs.

## Safety interpretation of the reference

| Reference feature / assumption | OVIS-1 scope |
|---|---|
| No visible ammunition in docs/reference | The project is restricted to **6 mm plastic airsoft BBs only** |
| No visible safety glasses / range | **ANSI Z87.1 / EN166 eye protection**, controlled backstop and fixed wheel guards/enclosures are mandatory; never aim at people, eyes or pets |
| Yellow/white pellets sometimes seen in generic airsoft references | Assumed standard **6 mm plastic airsoft BBs only**; no metal/steel/glass BBs or other projectiles |
| No speed data in the reference | **No velocity or Joule claims** are made by this repository |
| No physical build evidence | All CAD checks, renders, wiring and timing values are source/planning only and remain unverified on hardware |

The backside reference drove the 270° rear petal and compact tripod silhouette;
it did not prove hinge, pan, tilt, slide, feed or launcher mechanics. See
`docs/DESIGN.md` for the functional design and `docs/OPEN_ISSUES.md` for gates.
