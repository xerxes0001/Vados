# OVIS-1 · What was checked

[Home](../README.md) · [Part atlas](PARTS.md) · [Printing](PRINTING.md) · [Components](COMPONENTS.md) · [Motion](MOTION.md)

**23 STL files checked, 19 within the 0.1% volume limit, 4 flagged for review.** Physical assembly remains unverified. The [checksums](../data/SHA256SUMS) identify the exact files reviewed.

## Additional 18 files

The six frame designs, nine internal designs and three test or optional pieces are the original STL exports. All 18 reopened as single, closed, consistently wound meshes with finite vertices, positive volume and no zero-area faces. Each corresponding STEP file reopened as one valid solid. Four meshes exceeded the volume limit:

| Original STL | Volume difference from STEP | Status |
|---|---:|---|
| [turntable.stl](../turntable.stl) | −0.19967% | Review |
| [tilt_yoke.stl](../tilt_yoke.stl) | −0.11489% | Review |
| [pod_feed_crank_left.stl](../pod_feed_crank_left.stl) | −0.14609% | Review |
| [pod_feed_crank_right.stl](../pod_feed_crank_right.stl) | −0.14609% | Review |

The [18-file measurement table](../data/additional.csv) lists dimensions, face counts, volumes, comparison results and source STEP hashes. The other 14 met the volume limit. The detailed bounds and self-intersection checks below apply only to the five exterior files.

## Five corrected exterior files

| Mesh | Triangles | Earlier volume error | Current volume error | Largest bounding-coordinate difference (mm) |
|---|---:|---:|---:|---:|
| [Left shell](../shell_left.stl) | 134,620 | −4.6053% | −0.0194% | 0.000605 |
| [Right shell](../shell_right.stl) | 134,536 | −9.4593% | −0.0201% | 0.000066 |
| [Left shield](../shield_left.stl) | 78,110 | −4.1078% | −0.0025% | 0.000175 |
| [Right shield](../shield_right.stl) | 78,064 | −4.1078% | −0.0030% | 0.000175 |
| [Petal](../petal.stl) | 9,526 | −1.1499% | −0.0067% | 0.003151 |

An earlier file could be closed and still enclose the wrong volume. The right shell showed the largest discrepancy. All five were exported again from their individual STEP solids with **0.008 mm absolute deflection** and **0.10 rad angular deflection**. These control how curved surfaces become triangles. They are not printer tolerances.

### Evidence and interpretation

1. **Identity.** STL hashes and face counts were compared with the corrected export record. Each local source STEP reopened as one solid. The [CSV](../data/exterior.csv) preserves source hashes and independent readback measurements; the source STEP files are not included here.
2. **Volume.** The signed difference is `100 × (STL volume − STEP volume) / STEP volume`. Negative values mean the triangles enclose slightly less volume. The absolute acceptance limit was 0.1%. Volumes are in mm³. Last digits may vary with numerical integration.
3. **Bounds.** After aligning the export origins, the six minimum and maximum XYZ coordinates were compared. The largest difference per file is shown above; the review limit was 0.02 mm. This cannot establish wall thickness or distance between every pair of surfaces.
4. **Topology.** Every file had finite coordinates, one connected component, consistently oriented faces, positive volume and two incident faces per edge. No open edges, non-manifold vertices, duplicate faces or zero-area triangles were found.
5. **Intersections.** A separate triangle-pair check found no self-intersections at zero or 0.0000001 mm tolerance. Nearly coplanar pairs were flagged at a looser tolerance. The custom checker was tested on known clean and intersecting geometry; this is not certification by a second CAD kernel.
6. **Triangle shape.** Narrow triangles remain. In the petal, 2,506 of 9,526 faces have a minimum angle below 10° (26.3%). None had zero area. Inspect contours before accepting any slicer repair. The [section diagram](../media/sections.png) gives a baseline for comparison.

## Verify a download

In a checkout or extracted source archive, run from the folder that contains `petal.stl`:

```sh
sha256sum -c data/SHA256SUMS
```

On macOS use `shasum -a 256 -c data/SHA256SUMS`. In PowerShell, `Get-FileHash -Algorithm SHA256 *.stl` prints hashes to compare against the list. Expect 23 matches, including the four files marked **Review**. If a hash differs, check the revision and whether the browser saved a GitHub page instead of the raw STL. Re-download before trying a repair.

Matching hashes confirm that your files match this review. Reproducing the STEP comparison also requires the corresponding source solids. [The original five-file revision](https://github.com/xerxes0001/Vados/commit/61aca1e789a17b9436cae98833ab8b0a1838f240) identifies the exact mesh baseline.

## Open engineering questions

| Area | Evidence still needed |
|---|---|
| Printing | Actual slicer previews, printer and material profiles, dimensional measurements, support marks and finish photos. [Record a trial](../data/print-log.csv). |
| Camera and lighting | An unobstructed field of view throughout motion, secure carrier attachment and adequate edge material at the light mounts. Earlier checks found obstruction at two upper angles. |
| Fastening and service access | Clearance for the rear washer, verified attachment points and evidence of shaft, joint and bearing retention. |
| Moving geometry | Clearance through the complete range with all hardware represented. A sequence of convincing rendered poses cannot prove this. |
| Electronics | Measured board envelopes, secure supports, connector access, cable movement, power isolation and thermal behaviour. |
| Stability and control | Actual mass distribution, foot contact, stability and compatible control software. The legacy controller assumed another layout. |

The earlier full CAD run recorded 21 passing targets before the five corrections. It was not rerun for this STL publication. Earlier bundles and manufacturing records are not a substitute for a new assembly review.
