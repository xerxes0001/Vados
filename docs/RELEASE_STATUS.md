# OVIS-1 release review

**On hold.** No print set is approved. Keep the hardware unpowered. The default firmware configuration is blocked because the legacy controller assumes a different mechanical layout. The source check does not affect earlier binaries or installed devices.

## Which revision am I looking at?

| Revision | What the evidence covers |
|---|---|
| Hidden hub · archived source in this repository | The [historical CAD report](../cad/verification.json) lists 24 part types and 19 passing targets. Its output paths refer to retired files. [Mass estimates](MASS_REPORT.md) and the [gallery](GALLERY.md) describe this revision. |
| Open core · separate development review | The later inventory lists 23 part types and 21 passing targets. Its geometry and report are not included here. Its file checks and discrepancies are summarized below. |

The retired distribution copies contained two obsolete parts, lacked one current part and had eight changed files. Only 14 of the 23 expected STLs matched. Generated STLs, STEP exports and ZIPs were removed from the default branch to prevent mixing revisions. Git history is preserved.

## What the latest review found

The 23 development meshes were closed, consistently wound volumes. The 23 part STEP files and three assembly entries passed file-size and format checks. One assembly was a duplicate. Only the following covers received a fresh STEP solid readback. Each reopened as one valid solid, but the corresponding meshes differed in volume.

| Cover | STEP volume (mm³) | STL volume (mm³) | Relative difference |
|---|---:|---:|---:|
| Left shell | 45,420.69 | 43,328.92 | −4.61% |
| Right shell | 46,646.23 | 42,233.84 | −9.46% |
| Leg petal | 16,124.34 | 15,938.93 | −1.15% |

The differences persisted at two integration precisions. They measure volume, not dimensional error. Their cause is unresolved. No full CAD rebuild or physical fit test was performed in this review.

## Open issues

- Camera visibility and attachment, rear washer access and joint retention remain unresolved.
- Intermediate motion checks omit some hardware. Electronics envelopes exclude supports and wiring.
- The animation illustrates movement only. The legacy host tests do not verify the stationary controller or physical operation.
- Purchased hardware dimensions, stability, loads and emergency isolation have not been physically validated.

See [historical open issues](OPEN_ISSUES.md) and [safety notes](SAFETY.md). This review supersedes any release or download statements in the older planning documents.
