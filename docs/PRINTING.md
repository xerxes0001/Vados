# Printing and inspection guide: cosmetic exterior display pieces

[Home](../README.md) · [Part atlas](PARTS.md) · [Mesh checks](VALIDATION.md) · [Print log](../data/print-log.csv)

> **Getting a quote for the whole model?** Send the [one-page quantity sheet](../data/quantity-sheet.pdf) or [spreadsheet](../data/quantities.csv) with the files. The model uses 20 of the 23 designs in 25 positions. A default order of one per file includes three extras and misses five repeat positions. Four meshes need review, and the guard has a mirrored instance. [Read the handoff notes](../README.md#asking-a-print-shop-for-a-quote) before ordering.

This guide covers only the five exterior STLs in the [23-part atlas](PARTS.md). They represent seven white covers: one left and one right shell, one left and one right shield, and three copies of the same petal. The initial design called for white PLA+ on these cosmetic surfaces. No physical print has been documented. Start with your printer manufacturer’s profile for the actual filament, nozzle and machine.

![Sections through each of the five meshes, at three heights](../media/sections.png)

**Read across each row.** These are horizontal cuts through the files at a common scale. Cyan follows the mesh boundary, not the nozzle path. Notice how the shell sections change near the top and how little material the petal presents near the bed. Compare these outlines with the corresponding heights in the slicer before accepting any automatic repair.

## Measured inventory

| Piece | STL file | Triangles | Measured X × Y × Z (mm) | Z=0 contact (mm²) |
| --- | --- | ---: | --- | ---: |
| Petal | [`petal.stl`](../petal.stl) | 9,526 | 20.08 × 73.37 × 86.00 | 34.14 |
| Shell, left | [`shell_left.stl`](../shell_left.stl) | 134,620 | 65.69 × 140.89 × 170.00 | 281.93 |
| Shell, right | [`shell_right.stl`](../shell_right.stl) | 134,536 | 65.69 × 140.89 × 170.00 | 281.93 |
| Shield, left | [`shield_left.stl`](../shield_left.stl) | 78,110 | 65.46 × 106.00 × 132.00 | 141.11 |
| Shield, right | [`shield_right.stl`](../shield_right.stl) | 78,064 | 65.46 × 106.00 × 132.00 | 141.11 |

**How the numbers were obtained.** A Python script read the five exterior STLs above, took the minimum and maximum of every triangle vertex on each axis, and computed `X = Xmax − Xmin`, `Y = Ymax − Ymin`, and `Z = Zmax − Zmin`. STL has no unit declaration; coordinates are treated here as millimeters. Values are rounded to 0.01 mm. "Z=0 contact" is the summed area of triangles lying in the `Z=0` plane (within 0.001 mm), rounded to 0.01 mm².

**Mesh observations.** All five files are binary STL, form one connected component, have no boundary edges, no non-manifold edges (every edge is shared by exactly two triangles), consistent winding, no zero-area triangles, and sit within 0.000001 mm of `Z=0` in their file orientation. These are basic topology and geometry observations only; see [the separate self-intersection review](VALIDATION.md) for further checks. Wall thickness and printability remain unverified. Extents are bounding boxes, not wall thickness or minimum feature size.

## Slicer terms

These are material-extrusion (filament) slicer terms used below. Resin slicers use different controls, such as exposure, rafts, support density, hollowing, and drain holes; no resin settings are given here.

| Term | Meaning in this guide |
| --- | --- |
| **Slicer, slicing** | Software that converts an STL into per-layer toolpaths and machine code. Its sliced preview is a visualization, not physical validation. |
| **STL, units, scale** | STL stores triangle geometry, not print settings or units. Slicers read these coordinates at 100% as millimeters. Scaling changes the measured extents and is outside this guide. |
| **Build plate (bed), placement** | The virtual print surface. The part plus any supports, brim, raft, or skirt must fit inside the usable area. |
| **Orientation** | How the part is rotated on the bed. The baseline here is the imported file orientation: `+Z` up with minimum Z at the bed. |
| **Layer height, first layer** | The thickness of each horizontal slice and the initial layer. Layer height controls vertical stepping in the preview. No value is prescribed. |
| **Walls / perimeters, top and bottom layers** | Outer contours and solid skin layers. Fine edges or ribs may receive too few complete lines; inspect them in the sliced preview. No counts are prescribed. |
| **Infill** | Sparse interior support pattern. It affects mass and top-surface support; it is not a structural qualification for these display pieces. |
| **Overhang, bridge, island** | An overhang is a region printed over air; a bridge spans between two supported points; an island is a new cross-section with nothing beneath it. Preview flags are heuristics, not proof that a feature will fail or succeed. |
| **Supports, interface, tree supports** | Sacrificial structures under overhangs. Interface is the contact layer between support and part. Tree (organic) supports branch to save material and can reach recesses, but all supports can leave marks. |
| **Brim, raft, skirt** | Bed-adhesion aids. A brim attaches around the part base and must be trimmed; a raft sits under the whole part and needs more cleanup; a skirt is an offset outline that does not touch the part. |
| **Seam, retraction, stringing** | The z-seam is where outer wall loops start and stop, often leaving a line of marks. Travel moves with insufficient retraction can leave strings between points. Both are visible concerns on cosmetic faces. |
| **Toolpath, sliced preview, G-code** | The per-layer extrusion paths and machine code a slicer generates. A clean preview is not evidence of a successful physical print. |
| **Manifold, mesh repair** | A closed, edge-connected mesh. All five files pass the basic closed-edge check above. Slicer repair or editing can alter geometry, so recheck extents and features if it is used. |

## Standalone display preview (nonfunctional)

Preview one file at a time. A slicer can generate the entire preview without a printer connection. Save a separate project for each orientation so you can compare the same feature between trials.

1. **Import at 100% with no automatic edits.** Load only one STL at a time. Keep units as millimeters and 100% scale. For the baseline preview, disable auto-scale, auto-orientation, auto-splitting, and automatic repair.
2. **Match the extents to the table.** Check the slicer's X, Y, and Z bounds against the measured inventory, reading them to 0.01 mm if the interface allows. A real mismatch means a unit, scale, import, or edit problem; resolve it before previewing further.
3. **Confirm the baseline placement.** The part should sit upright on the bed with its minimum Z at zero. Do not sink or float it. Preview each piece alone so its contact area, supports, and seams belong to that piece only.
4. **Check usable-bed fit including attachments.** Judge fit after enabling the attachment preview you are considering: part width alone is not enough. The tallest files are the shells at 170.00 mm, and the largest X or Y extent is 140.89 mm; whether these fit, with supports and brim, depends on the actual printer.
5. **Slice for preview and inspect every layer.** Check the first layer and base contact, overhang and bridge flags, island locations, thin walls or gaps in fine detail, top surfaces, z-seam placement on visible faces, and travel moves that could string across cosmetic surfaces. Toggle supports or adhesion aids only as preview experiments, and note any choice you make.
6. **Review the piece-specific notes below, then decide.** A preview "pass" means the file imported at the table dimensions, fit the usable bed, and had any visible concerns resolved or explicitly accepted for your setup. It is not a promise that a print will succeed.

### Per-piece preview notes

- **`petal.stl` (petal):** Smallest overall at 20.08 × 73.37 × 86.00 mm, but its `Z=0` contact is only 34.14 mm² and it is 86.00 mm tall. Concentrate on first-layer contact, tall-part stability, support contact on curved faces, and the fine upper region. About 2.7% of its mesh surface area is steeply downward-facing (overhang beyond 45° from vertical; face-normal Z < −0.707), a common support-preview indicator. Its small size does not guarantee it is the easiest piece.
- **`shell_left.stl` and `shell_right.stl` (shells):** Largest and tallest at 65.69 × 140.89 × 170.00 mm, with 281.93 mm² at `Z=0`. About 13.8% (left) and 14.0% (right) of their mesh surface area is steeply downward-facing by the same measure, so a typical 45° overhang preview will likely flag substantial support regions in the imported upright orientation. Inspect where supports would contact exterior faces and how much bed area supports and any brim would consume. The two files have different triangle counts (134,620 vs 134,536); preview each separately.
- **`shield_left.stl` and `shield_right.stl` (shields):** 65.46 × 106.00 × 132.00 mm, with 141.11 mm² at `Z=0`. About 0.7% of their mesh surface area is steeply downward-facing by the same measure, but both shields still need base-contact, thin-edge, and curved-surface checks. The two files have different triangle counts (78,110 vs 78,064), and their `Z=0` footprint extents mirror in X in file coordinates; preview each separately.

The 45° figure above is a common slicer preview convention, not a recommended print setting.

## Pitfalls

- **The STL is not a print recipe.** Geometry does not choose material, nozzle, layer height, temperature, speed, walls, infill, supports, or adhesion aids. Any profile is the operator's responsibility; nothing here is a validated profile.
- **Auto-fixes can change the part.** Auto-orient, auto-scale, repair, boolean union, or splitting may change dimensions, support needs, or surface detail. Re-run the extents check after any such step; if only a preview is intended, start from a fresh import.
- **Bounding box and contact area are not thickness or strength.** Thick-looking extents do not prove walls or ribs are substantial enough to handle. These are cosmetic display meshes; no structural, load-bearing, or mechanism-fit use is supported.
- **Upright is a baseline, not an optimum.** All five start at `Z=0`, but rotating a part changes contact, supports, seams, and visible layer lines. The petal's 34.14 mm² contact patch under an 86.00 mm height is especially worth reviewing for adhesion and stability. Preview any alternative orientation as a separate experiment and do not assume it improves results.
- **Supports and brim touch cosmetic surfaces.** Marks, pits, or frayed edges can remain after removal, especially near fine curves or thin edges. More supports can make removal harder, and tree supports can reach recessed exterior detail. Inspect every predicted contact point before printing.
- **Overhang warnings are only heuristics.** Cooling, bridging, geometry, material, and profile can change outcomes. The shells' steep-overhang area (13.8% left, 14.0% right) deserves particular preview attention, but a low percentage on the shields or petal does not guarantee support-free printing.
- **Left and right are separate exports.** Their bounding boxes match or nearly match, and the shields' base footprint extents mirror, but their triangle counts differ. Do not assume one file substitutes for the other, merge them, or rescale them to force a fit.
- **Curved cosmetic faces show process marks.** Layer stepping, z-seams, blobs, and stringing are easiest to see on smooth curved exteriors and in glossy or dark finishes. Inspect the sliced toolpath and plan finishing rather than assuming an as-printed surface.
- **High triangle counts can slow the preview.** The two shells exceed 134,000 triangles and the shields exceed 78,000 each. Wait for slicing to finish before judging a preview; a stalled pane is not missing geometry.

## First cosmetic trial

Start with a single piece before repeating a set. The petal uses the smallest envelope, but its narrow base makes it a poor choice if first-layer adhesion is inconsistent. Compare an upright and a tilted preview. Look for the orientation that keeps supports accessible and moves marks away from the visible face. For a shell, inspect the edges of the side opening with the preview slider: a new contour should have material or support below it.

Save the profile and the estimated time and filament mass in the [print log](../data/print-log.csv). Record measured values in separate columns when available. Compare like with like: weigh the part after removing sacrificial material, and note if the slicer estimate included supports. Photograph the bed-facing side, the visible side and any defect with a scale in the frame.

## Evaluation (if a print is made)

No physical evaluation has been performed or is claimed here. If an operator later prints a piece, evaluate it as a cosmetic display object and keep records separate from this guide.

- **Before printing:** confirmed preview pass for the exact STL, 100% scale, table dimensions matched, fit on the usable bed with supports and adhesion aids, and every flagged issue resolved or accepted. Record the file, slicer profile reference, material, and date.
- **Print and post-process appearance:** check for a warped or lifted base, layer shifts, gaps, under-extrusion, blobs, zits, stringing, cracks or delamination, z-seam marks, support or brim scars, and uneven layer stepping on curved faces. View the whole piece in consistent lighting before calling it acceptable.
- **Dimensions (optional):** caliper overall X, Y, and Z at clearly described points and record the as-printed values. Do not expect an exact match to the table: shrinkage, surface texture, supports, and finishing all affect measurements. No tolerance is specified here.
- **Cosmetic disposition:** mark each piece acceptable as-is, reworkable (see below), or rejected, against criteria chosen by the operator. This is an operator cosmetic judgment, not project validation of fit, strength, safety, or function.
- **If it fails:** record the observed failure and decide whether to change orientation or profile (with a new preview) or stop. Do not force-fit, drill, machine, or glue the piece to functional mechanisms or electrical parts to salvage it; these pieces are display-only.

## Finishing (cosmetic only)

Finishing is optional and applies only after a print is fully cooled and any supports, brim, or raft are removed according to the printer and material instructions. No finish or durability result is claimed.

1. **Remove sacrificial material.** Use the removal tool appropriate to the material, such as flush cutters or a deburring tool, and wear eye protection. Work slowly near fine edges and curved cosmetic faces; cut support or brim stubs close before sanding.
2. **Sand layer lines and marks.** Use a grit suited to the material and defect, then progress finer; avoid rounding crisp edges or erasing fine details. Sanding creates dust: ventilate and wear appropriate respiratory protection. Check manufacturer guidance for wet or dry sanding.
3. **Fill or prime if desired.** Choose filler or primer made for the specific material and test solvents or adhesives on an inconspicuous area first. Thin coats preserve detail better than heavy coats, which can soften fine features and change measured extents.
4. **Paint or clear-coat only if desired.** Follow product instructions, apply light coats in a ventilated area, and avoid direct flame or high heat that can warp thin cosmetic sections. Do not use mechanical cutting, drilling, or heat to fit a functional mechanism; trim only sacrificial print material.
5. **Re-inspect.** Check color and gloss consistency, missed sanding marks, coating buildup, and remaining support scars. The measured table applies to raw STL geometry, not to a finished object.

## Related documents

- [README](../README.md) — repository overview
- [PARTS](PARTS.md) — part information
- [VALIDATION](VALIDATION.md) — geometry checks and unresolved fit questions
- [COMPONENTS](COMPONENTS.md) — component context
- [MOTION](MOTION.md) — motion context
