# OVIS-1 · Illustrated part atlas

[Home](../README.md) · [Components](COMPONENTS.md) · [Printing](PRINTING.md) · [Motion](MOTION.md) · [Validation](VALIDATION.md)

![Open robot with labels for shells, shields, waist, frame, petals and tripod](../media/anatomy.png)

Select a **filename** to open its STL on GitHub, then **Download raw file** to save it. Select **Views** for a two-view card rendered from the mesh. A and B show opposite sides at the same elevation. The cards are scaled independently, so compare sizes using the [exterior measurements](../data/exterior.csv) and [other 18 measurements](../data/additional.csv). Left and right follow the model, not the viewer’s screen.

All **23 designs** have downloadable STLs. The animation uses **20 distinct designs in 25 positions**. The petal and leg each appear three times and the guard cover twice. Three additional designs are test or optional pieces. **Review** marks the four original STLs outside the [0.1% volume limit](VALIDATION.md#additional-18-files).

**Jump to:** [Exterior covers](#exterior-covers) · [Stationary base and upper frame](#stationary-base-and-upper-frame) · [Internal shapes](#internal-shapes) · [Test and optional pieces](#test-and-optional-pieces)

**Reading the cards.** Dimensions are the mesh’s overall X × Y × Z bounds in millimetres, rounded to 0.01 mm. Historical materials come from the CAD record; they have not been tested on a printer. For the counts on one page, use the [quantity sheet](../data/quantity-sheet.pdf) or [spreadsheet](../data/quantities.csv). The counts describe the model, including its [mirrored guard](#pod-guard-cover).

## Exterior covers

![Five exterior shapes](../media/exterior.png)

The shell pair forms the top, centre seam and back of the body. The large side openings are deliberate. Compare frames 0 and 21 in the [player](MOTION.md) to see which surfaces belong to the shields. A shield moves away from an opening; a petal stays with the leg.

### Left shell

[![Left shell, opposite views](../media/parts/shell_left.png)](../media/parts/shell_left.png)

[shell_left.stl](../shell_left.stl) · **1 in the display** · 65.69 × 140.89 × 170.00 mm · Historical material: PLA+ · [Open two-view card](../media/parts/shell_left.png)

- **Role:** The left half of the upper body cover. Together with the right shell it forms the domed crown, the centre seam and the back.
- **Notice:** In view A the tall white half shows a large rectangular side opening below the crown, with a narrow slit near the top edge. View B shows the hollow inside and a row of small tabs along the opening rim. The opening is a cut-out in the panel, not damage to the mesh.
- **Relates to:** The [right shell](#right-shell) completes the pair, and the opening in this half is the place the [left shield](#left-shield) occupies in the closed view.
- **Limits:** The card is scaled to its frame, so judge size from the dimensions above. Outer size match with the right shell does not imply the interiors match.

### Right shell

[![Right shell, opposite views](../media/parts/shell_right.png)](../media/parts/shell_right.png)

[shell_right.stl](../shell_right.stl) · **1 in the display** · 65.69 × 140.89 × 170.00 mm · Historical material: PLA+ · [Open two-view card](../media/parts/shell_right.png)

- **Role:** The right half of the upper body cover, opposite the left shell.
- **Notice:** The silhouette is nearly the mirror of the left half, with the narrow top slit and the rim tabs appearing on the opposite side in view A. View B again shows a hollow shell rather than a solid block.
- **Relates to:** Keep this file as its own design rather than mirroring the left shell: the outside dimensions are nearly identical, but the interior details and enclosed volume differ. Its side opening pairs with the [right shield](#right-shield).
- **Limits:** As with the left shell, the bounding box says nothing about wall thickness or about how the two halves meet in a physical object.

### Left shield

[![Left shield, opposite views](../media/parts/shield_left.png)](../media/parts/shield_left.png)

[shield_left.stl](../shield_left.stl) · **1 in the display** · 65.46 × 106.00 × 132.00 mm · Historical material: PLA+ · [Open two-view card](../media/parts/shield_left.png)

- **Role:** A separate side cover for the left opening in the shell.
- **Notice:** View A is a smooth, bowed outer face whose edges curl toward the body. View B shows the concave inner face, with two small square bosses that mark it as the inside.
- **Relates to:** In the closed pose this panel fills the left side of the silhouette. In the animation it moves away from the shell opening, unlike the petal below, which stays with its leg.
- **Limits:** The historical record describes this shield as a hingeless, mirror-derived counterpart of the right shield. No fit to the shell opening is claimed here; the provided left-shield STL is the reference for this side.

### Right shield

[![Right shield, opposite views](../media/parts/shield_right.png)](../media/parts/shield_right.png)

[shield_right.stl](../shield_right.stl) · **1 in the display** · 65.46 × 106.00 × 132.00 mm · Historical material: PLA+ · [Open two-view card](../media/parts/shield_right.png)

- **Role:** The matching side cover for the right opening in the shell.
- **Notice:** The broad panel curves in the opposite direction to the left shield. Its inner face in view B likewise carries two small square bosses, so the bosses’ side is the inside, whichever way the card is turned.
- **Relates to:** In the closed view the fine border around this panel is the break between the movable shield surface and the shell. It is a distinct file, not a second use of the left shield.
- **Limits:** Smooth outer faces can look featureless at a glance. Use the inner bosses in view B, rather than the curl direction alone, to tell the faces apart.

### Leg petal

[![Leg petal, opposite views](../media/parts/petal.png)](../media/parts/petal.png)

[petal.stl](../petal.stl) · **3 in the display** · 20.08 × 73.37 × 86.00 mm · Historical material: PLA+ · [Open two-view card](../media/parts/petal.png)

- **Role:** The short white cover that dresses the outside of each stationary leg. It is a cover, not the supporting leg itself.
- **Notice:** View A shows a rounded top tapering toward a narrow foot. View B shows the concave back, marked by two square bosses stacked vertically.
- **Relates to:** One design appears three times, once with each [stationary leg](#leg-stationary), at the front-right, front-left and rear positions shown in the animation.
- **Limits:** Because a single file is repeated, left-versus-right here comes from where each copy sits in the scene, not from different petal files. The historical record places the three positions at 30°, 150° and 270°.

## Stationary base and upper frame

![Stationary base and upper frame — historical CAD renders](../media/structure.png)

The lower hub, legs and petals provide a fixed reference. The circular plate and the frame above it move with the body in the animation. The motion is assigned in software; the drawings do not establish actual bearing travel.

### Tripod core

[![Tripod core, opposite views](../media/parts/tripod_core.png)](../media/parts/tripod_core.png)

[`tripod_core.stl`](../tripod_core.stl) · **1 in the display** · 87.94 × 76.16 × 44.00 mm · Historical material: PETG · [Views](../media/parts/tripod_core.png)

- **Role:** Central support — the open hub at the centre of the fixed tripod.
- **Notice:** A ring on top with a large central opening, projecting side blocks, and open space underneath in view A. That open ring is the quickest way to tell this hub from the solid-looking turntable plate.
- **Relates to:** The three legs project from this hub’s radial pads, the [turntable](#turntable) sits visually on top of it, and the [pan mount test coupon](#pan-mount-test-coupon) represents a local interface on it.
- **Limits:** The historical record describes side cheeks, overhead clamp bars, a top ring and three leg pads, with no drum or floor cap. Physical mounting remains unchecked, so the card alone should not be read as evidence of a fitted interface.

### Leg, stationary

[![Stationary tripod leg, opposite views](../media/parts/leg_stationary.png)](../media/parts/leg_stationary.png)

[`leg_stationary.stl`](../leg_stationary.stl) · **3 in the display** · 30.00 × 20.00 × 50.00 mm · Historical material: PETG · [Views](../media/parts/leg_stationary.png)

- **Role:** Tripod leg — the structural strut behind each petal cover.
- **Notice:** An angular strut with a broader rounded foot at the bottom, an offset upper arm, and a small side shelf part-way up. Small holes are visible on several faces in both views.
- **Relates to:** Three copies of this one design form the stance. In the closed view a [petal](#leg-petal) hides most of each leg, and the [optional foot pad](#foot-pad-stationary-optional) is a separate piece below the foot.
- **Limits:** The animation holds all three feet in place while the upper body turns. That is a rendering choice; it does not establish ground contact, load capacity, or stability.

### Turntable

[![Turntable waist platform, opposite views](../media/parts/turntable.png)](../media/parts/turntable.png)

[`turntable.stl`](../turntable.stl) · **Review** · **1 in the display** · 95.56 × 87.57 × 14.50 mm · Historical material: PETG · [Views](../media/parts/turntable.png)

- **Role:** Waist platform between the fixed base and the moving upper body.
- **Notice:** A shallow circular plate with a stepped rim, small holes around the top face, a centre hole, and small squared tabs at one part of the rim. Both views look similar because the plate is nearly round.
- **Relates to:** It sits visually between the fixed [tripod core](#tripod-core) below and the shell and [tilt yoke](#tilt-yoke) above, largely concealed by the shell in assembled views.
- **Limits:** Marked **Review**: in the 18-file measurements this original export differs from its STEP volume by −0.19967%, outside the 0.1% limit. The hidden interface beneath it has no clearance or retention evidence in this atlas.

### Tilt yoke

[![Tilt yoke upright frame, opposite views](../media/parts/tilt_yoke.png)](../media/parts/tilt_yoke.png)

[`tilt_yoke.stl`](../tilt_yoke.stl) · **Review** · **1 in the display** · 77.93 × 77.96 × 111.00 mm · Historical material: PETG · [Views](../media/parts/tilt_yoke.png)

- **Role:** Upright frame rising from the waist platform toward the upper frame.
- **Notice:** A round foot with holes, a narrow stem, and a tall rectangular window frame near the top, with a circular ring visible crossing the frame at mid-height. The tall, narrow profile separates it from the low, wide cradle.
- **Relates to:** It stands on the [turntable](#turntable) area and supports the region occupied by the [cradle](#cradle). Despite the name, the animation does not demonstrate independent tilt of this part.
- **Limits:** Marked **Review** for a −0.11489% volume difference in the 18-file measurements. Shaft, joint and bearing retention for this area remain open questions in the validation record.

### Cradle

[![Cradle interior support frame, opposite views](../media/parts/cradle.png)](../media/parts/cradle.png)

[`cradle.stl`](../cradle.stl) · **1 in the display** · 140.00 × 81.00 × 116.00 mm · Historical material: PETG · [Views](../media/parts/cradle.png)

- **Role:** Interior support frame inside the shell.
- **Notice:** An open rectangular skeleton rather than a solid box: crosspieces and shelves, two upright plates pierced with holes, tall tabs at the top corners, and long edges running front to back.
- **Relates to:** The historical note describes fixed lateral rails and shelves as part of this same frame. In assembled views only fragments show through the shell side openings.
- **Limits:** The bounding box is large but mostly empty space, so the dimensions describe the frame’s envelope, not a solid block. Contents and mounting points are not established by the card.

### Camera mount

[![Camera carrier mount, opposite views](../media/parts/camera_mount.png)](../media/parts/camera_mount.png)

[`camera_mount.stl`](../camera_mount.stl) · **1 in the display** · 68.00 × 5.50 × 28.50 mm · Historical material: PLA+ · [Views](../media/parts/camera_mount.png)

- **Role:** Camera carrier — modelled support geometry for a camera.
- **Notice:** A thin long bar, much longer than it is tall, with a row of small holes across its broad face, two short projecting tabs on the reverse face, and a small notch in the top edge.
- **Relates to:** It sits high inside the shell, above the [cradle](#cradle) in the frame stack. It is distinct from any camera or circuit board.
- **Limits:** The fixing points and a clear field of view through the full range of poses are unresolved. The holes and tabs are visible features only; the card does not show what attaches to them.

## Internal shapes

![Internal shapes — historical CAD renders](../media/internal.png)

These historical models give the open view its silhouette. The names describe the original CAD organisation. The animation moves these forms as groups; it does not simulate internal actuation.

Entries in this group identify shapes visually and by their broad conceptual place in the historical CAD only.

### Pod module, left

[![Left internal housing, opposite views](../media/parts/pod_module_left.png)](../media/parts/pod_module_left.png)

[`pod_module_left.stl`](../pod_module_left.stl) · **1 in the display** · 67.25 × 93.50 × 86.00 mm · Historical material: PETG · [Views](../media/parts/pod_module_left.png)

- **Role:** Left internal housing.
- **Notice:** A deep, open-sided box frame with a stepped top, a square boss on top, and a long flat rail projecting from the top side. In card view A that rail extends to the right of the image; view B shows a side wall with two round holes.
- **Relates to:** The left-handed counterpart of the [right pod module](#pod-module-right). In the open view it forms part of the left internal silhouette behind the shell opening.
- **Limits:** The historical record labels this the left form of a mirrored pair. That label explains the handedness; it is not, by itself, a claim about contents or fit.

### Pod module, right

[![Right internal housing, opposite views](../media/parts/pod_module_right.png)](../media/parts/pod_module_right.png)

[`pod_module_right.stl`](../pod_module_right.stl) · **1 in the display** · 67.25 × 93.50 × 86.00 mm · Historical material: PETG · [Views](../media/parts/pod_module_right.png)

- **Role:** Right internal housing.
- **Notice:** The opposing box form, with the open face and top projections reversed relative to the left housing. In card view A the long top rail extends to the left of the image, and view B shows the two round holes in the side wall.
- **Relates to:** Pair this card with the [left pod module](#pod-module-left) to confirm the side: compare the direction of the top rail and the offset of the square top boss.
- **Limits:** Left and right housings share the same listed dimensions and historical material, but they are separate STL files. Use the file for the side being identified.

### Pod guard cover

[![Pod guard panel with scalloped edge, opposite views](../media/parts/pod_guard_cover.png)](../media/parts/pod_guard_cover.png)

[`pod_guard_cover.stl`](../pod_guard_cover.stl) · **2 in the display** · 2.50 × 46.00 × 62.00 mm · Historical material: PETG · [Views](../media/parts/pod_guard_cover.png)

- **Role:** Guard panel. The historical note describes it as an outer guard/clamp cover.
- **Notice:** A broad, flat, thin plate with two large semicircular scallops cut into one long edge, and five small holes visible across its face. The scalloped edge is the fastest identifying feature; it appears on opposite sides of the card in views A and B because the views are opposite.
- **Relates to:** Both display instances share this one file name, and neither instance is an exterior side shield. The historical CAD treats the opposite-side instance as mirrored.
- **Limits:** That single file represents both display positions, with the left instance mirrored in CAD. Mirroring in the model does not by itself establish identical fit on both sides, so no such claim is made here.

### Pod feed pusher, left

[![Left slider form, opposite views](../media/parts/pod_feed_pusher_left.png)](../media/parts/pod_feed_pusher_left.png)

[`pod_feed_pusher_left.stl`](../pod_feed_pusher_left.stl) · **1 in the display** · 19.20 × 36.00 × 69.00 mm · Historical material: PETG · [Views](../media/parts/pod_feed_pusher_left.png)

- **Role:** Left slider form.
- **Notice:** A slender vertical stem with a broad flat top plate pierced by a rectangular slot, and a low cross-shaped foot at the other end. In card view A a small circular hole sits on the left arm of the foot cross.
- **Relates to:** The tall T-like silhouette separates this form from the short crank arms below. Its handed counterpart is the [right slider form](#pod-feed-pusher-right); compare the foot cross, not the nearly identical top plate.
- **Limits:** The top slot looks much the same from both sides. Identification of left versus right rests on the offset detail at the foot, as shown in the paired cards.

### Pod feed pusher, right

[![Right slider form, opposite views](../media/parts/pod_feed_pusher_right.png)](../media/parts/pod_feed_pusher_right.png)

[`pod_feed_pusher_right.stl`](../pod_feed_pusher_right.stl) · **1 in the display** · 19.20 × 36.00 × 69.00 mm · Historical material: PETG · [Views](../media/parts/pod_feed_pusher_right.png)

- **Role:** Right slider form.
- **Notice:** The opposing slender stem, again with a slotted flat top. In card view A the small circular hole at the foot sits on the right arm of the low cross, the reverse of the left card.
- **Relates to:** Its offset details are handed relative to the [left slider form](#pod-feed-pusher-left), although both shapes look alike edge-on and share the same listed dimensions.
- **Limits:** Do not identify this part from the top plate alone. Turn to the foot cross in views A and B, where the left–right difference is visible.

### Pod feed crank, left

[![Left short arm, opposite views](../media/parts/pod_feed_crank_left.png)](../media/parts/pod_feed_crank_left.png)

[`pod_feed_crank_left.stl`](../pod_feed_crank_left.stl) · **Review** · **1 in the display** · 9.99 × 19.00 × 7.50 mm · Historical material: PETG · [Views](../media/parts/pod_feed_crank_left.png)

- **Role:** Left short arm.
- **Notice:** A small, flat link with a wide circular opening through a ring at one end and a raised cylindrical peg at the other. In card view A the ring is on the left and the raised peg on the right.
- **Relates to:** Its short silhouette separates it from the longer [slide crank](#slide-crank-left). The [right short arm](#pod-feed-crank-right) reverses the peg side in the same view.
- **Limits:** Marked **Review**: the 18-file measurements give −0.14609% against its STEP volume, outside the 0.1% limit. The card shows the shape only; no motion is implied by the still views.

### Pod feed crank, right

[![Right short arm, opposite views](../media/parts/pod_feed_crank_right.png)](../media/parts/pod_feed_crank_right.png)

[`pod_feed_crank_right.stl`](../pod_feed_crank_right.stl) · **Review** · **1 in the display** · 9.99 × 19.00 × 7.50 mm · Historical material: PETG · [Views](../media/parts/pod_feed_crank_right.png)

- **Role:** Right short arm.
- **Notice:** The matching short link, with the raised peg on the opposite side to the left card: in view A the peg is on the left and the ring with its wide opening on the right.
- **Relates to:** Pair the two short-arm cards to confirm the side. Both are much smaller and shorter than the long slide arms in the entries that follow.
- **Limits:** Also marked **Review**, with the same −0.14609% volume difference as the left crank in the measurement table. Cards are scaled independently, so compare the listed 19.00 mm length rather than image size.

### Slide crank, left

[![Left long arm, opposite views](../media/parts/slide_crank_left.png)](../media/parts/slide_crank_left.png)

[`slide_crank_left.stl`](../slide_crank_left.stl) · **1 in the display** · 33.60 × 11.00 × 8.20 mm · Historical material: PETG · [Views](../media/parts/slide_crank_left.png)

- **Role:** Left long arm.
- **Notice:** An elongated flat arm ending in a ring with a circular opening, with a small cylindrical peg dropping from the far narrow tip. In card view A the peg is at the left tip and the ring at the right.
- **Relates to:** The companion [right long arm](#slide-crank-right) reverses those ends. Its 33.60 mm length also distinguishes it from the short pod feed cranks above.
- **Limits:** The offset at the narrow tip is easier to see in view B than edge-on in view A. Judge the side from the peg-and-ring arrangement, not from length alone.

### Slide crank, right

[![Right long arm, opposite views](../media/parts/slide_crank_right.png)](../media/parts/slide_crank_right.png)

[`slide_crank_right.stl`](../slide_crank_right.stl) · **1 in the display** · 33.60 × 11.00 × 8.20 mm · Historical material: PETG · [Views](../media/parts/slide_crank_right.png)

- **Role:** Right long arm.
- **Notice:** The companion long arm, with the ring on the left and the small peg at the far tip on the right in card view A — the reverse of the left card.
- **Relates to:** Compare the direction of the end peg with the [left long arm](#slide-crank-left) rather than relying on the shared outline. Both long arms are separate files.
- **Limits:** At card scale the two long arms can look interchangeable. The listed dimensions are identical, so the peg position in each view is the identifying feature.

## Test and optional pieces

![Test and optional pieces — historical CAD renders](../media/test.png)

These three entries do not appear in the animation. A coupon is a small test shape used to inspect a feature separately. No measured coupon results are available.

### Pan mount test coupon

[![Pan mounting test frame, opposite views](../media/parts/pan_mount_test_coupon.png)](../media/parts/pan_mount_test_coupon.png)

[`pan_mount_test_coupon.stl`](../pan_mount_test_coupon.stl) · **0 in the display** · 28.00 × 62.00 × 4.00 mm · Historical material: PETG · [Views](../media/parts/pan_mount_test_coupon.png)

- **Role:** Mounting sample.
- **Notice:** A long, flat rectangular frame with one large central window and two smaller openings near each short end. Both card views look alike because the frame is flat and nearly symmetrical.
- **Relates to:** It represents a local interface on the central [tripod core](#tripod-core), taken from the historical CAD as a separate test shape. That single large window distinguishes it from the [general fit sample](#fit-coupon).
- **Limits:** This is a test piece only, with a display count of 0 and no measured result recorded. Its openings identify the sampled interface shape; they are not an assembly part in the animation.

### Foot pad, stationary optional

[![Optional foot pad slab, opposite views](../media/parts/foot_pad_stationary_optional.png)](../media/parts/foot_pad_stationary_optional.png)

[`foot_pad_stationary_optional.stl`](../foot_pad_stationary_optional.stl) · **0 in the display** · 20.00 × 14.00 × 2.00 mm · Historical material: TPU · [Views](../media/parts/foot_pad_stationary_optional.png)

- **Role:** Optional pad.
- **Notice:** A low, solid slab with rounded corners and plain faces. Views A and B are almost indistinguishable, which itself separates this piece from the perforated test plates.
- **Relates to:** In the historical notes it represents the foot contact surface beneath a [stationary leg](#leg-stationary). It is separate from both the leg foot and the petal cover.
- **Limits:** The historical record classifies this design as optional and print-only, and the display count here remains **0**. The atlas makes no claim about contact, grip, or attachment.

### Fit coupon

[![General fit test plate, opposite views](../media/parts/fit_coupon.png)](../media/parts/fit_coupon.png)

[`fit_coupon.stl`](../fit_coupon.stl) · **0 in the display** · 90.00 × 70.00 × 8.00 mm · Historical material: PETG · [Views](../media/parts/fit_coupon.png)

- **Role:** General fit sample.
- **Notice:** A flat test plate carrying several dissimilar openings at once: a long rectangular window, a smaller rectangular cut-out, a semicircular scallop, and a row of small round holes of differing sizes.
- **Relates to:** Unlike the [pan mount test coupon](#pan-mount-test-coupon), which centres on one window, this plate collects mixed test features in a single flat piece. The historical coupon check was CAD-only.
- **Limits:** A test piece with a display count of 0 and no measured coupon results available. The mixed openings are sampling features, to be read as a test pattern rather than as a part shape.

[Inspect the physical component examples →](COMPONENTS.md)
