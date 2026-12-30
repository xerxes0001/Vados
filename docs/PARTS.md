# OVIS-1 · Illustrated part atlas

[Home](../README.md) · [Components](COMPONENTS.md) · [Printing](PRINTING.md) · [Motion](MOTION.md) · [Validation](VALIDATION.md)

![Open robot with labels for shells, shields, waist, frame, petals and tripod](../media/anatomy.png)

Select a **filename** to open its STL on GitHub, then **Download raw file** to save it. Select **Views** for a two-view card rendered from the mesh. A and B show opposite sides at the same elevation. The cards are scaled independently, so compare sizes using the [exterior measurements](../data/exterior.csv) and [other 18 measurements](../data/additional.csv). Left and right follow the model, not the viewer’s screen.

All **23 designs** have downloadable STLs. The animation uses **20 distinct designs in 25 positions**. The petal and leg each appear three times and the guard cover twice. Three additional designs are test or optional pieces. **Review** marks the four original STLs outside the [0.1% volume limit](VALIDATION.md#additional-18-files).

## Exterior covers

![Five exterior shapes](../media/exterior.png)

The shell pair forms the top, centre seam and back of the body. The large side openings are deliberate. Compare frames 0 and 21 in the [player](MOTION.md) to see which surfaces belong to the shields. A shield moves away from an opening; a petal stays with the leg.

### Left shell

[![Left shell, opposite views](../media/parts/shell_left.png)](../media/parts/shell_left.png)

[shell_left.stl](../shell_left.stl) · **1 in the display** · [Open two-view card](../media/parts/shell_left.png)

The tall white half with a long centre edge. In view A, follow the inside rim of the side opening up into the domed crown. The opening is a cutout in the panel, not a broken mesh.

### Right shell

[![Right shell, opposite views](../media/parts/shell_right.png)](../media/parts/shell_right.png)

[shell_right.stl](../shell_right.stl) · **1 in the display** · [Open two-view card](../media/parts/shell_right.png)

The opposite half completes the crown. Its outer dimensions are nearly identical to the left half, but the interior details and enclosed volume differ. Keep both files rather than mirroring one.

### Left shield

[![Left shield, opposite views](../media/parts/shield_left.png)](../media/parts/shield_left.png)

[shield_left.stl](../shield_left.stl) · **1 in the display** · [Open two-view card](../media/parts/shield_left.png)

A broad, bowed panel that fills the left side of the silhouette. The edge curls toward the body. Compare the smooth outer face with the hollow side in the second view.

### Right shield

[![Right shield, opposite views](../media/parts/shield_right.png)](../media/parts/shield_right.png)

[shield_right.stl](../shield_right.stl) · **1 in the display** · [Open two-view card](../media/parts/shield_right.png)

The matching right cover curves in the opposite direction. In the closed view the fine border around this panel is the break between the movable surface and the shell.

### Leg petal

[![Leg petal, opposite views](../media/parts/petal.png)](../media/parts/petal.png)

[petal.stl](../petal.stl) · **3 in the display** · [Open two-view card](../media/parts/petal.png)

The short white cover below the waist. Its rounded top and taper toward the foot distinguish it from either side shield. Three copies of this one design dress the fixed tripod. The petal is not the supporting leg.

## Stationary base and upper frame

![Stationary base and upper frame — historical CAD renders](../media/structure.png)

The lower hub, legs and petals provide a fixed reference. The circular plate and the frame above it move with the body in the animation. The motion is assigned in software; the drawings do not establish actual bearing travel.

| STL | Card | In display | Role | What to look for |
|---|---|---:|---|---|
| [`tripod_core.stl`](../tripod_core.stl) | [Views](../media/parts/tripod_core.png) | 1 | Central support | An open, ring-topped hub with projecting supports. Its central opening distinguishes it from the solid-looking turntable. Physical mounting remains unchecked. |
| [`leg_stationary.stl`](../leg_stationary.stl) | [Views](../media/parts/leg_stationary.png) | 3 | Tripod leg | An angular dark strut with a broader foot and an offset upper end. A petal hides most of it in the closed view. The animation keeps all three feet stationary. |
| [`turntable.stl`](../turntable.stl) · **Review** | [Views](../media/parts/turntable.png) | 1 | Waist platform | A shallow circular plate with a stepped rim and small openings. It sits visually between the fixed centre and the moving body, largely concealed by the shell. |
| [`tilt_yoke.stl`](../tilt_yoke.stl) · **Review** | [Views](../media/parts/tilt_yoke.png) | 1 | Upright frame | A tall upright on a round foot with a prominent opening near the top. It is distinct from the low, wide cradle. The animation does not demonstrate independent tilt. |
| [`cradle.stl`](../cradle.stl) | [Views](../media/parts/cradle.png) | 1 | Interior support frame | An open rectangular skeleton with crosspieces, upright tabs and long edges. In the assembled view, only fragments are visible through the side openings. |
| [`camera_mount.stl`](../camera_mount.stl) | [Views](../media/parts/camera_mount.png) | 1 | Camera carrier | A thin bar with short projecting tabs. This is the modelled carrier, not a camera or circuit board. The fixing points and clear field of view are unresolved. |

## Internal shapes

![Internal shapes — historical CAD renders](../media/internal.png)

These historical models give the open view its silhouette. The names describe the original CAD organisation. The animation moves these forms as groups; it does not simulate internal actuation.

| STL | Card | In display | Role | What to look for |
|---|---|---:|---|---|
| [`pod_module_left.stl`](../pod_module_left.stl) | [Views](../media/parts/pod_module_left.png) | 1 | Left internal housing | A deep, open-sided box with a stepped top. Compare the offset projections to the right housing to identify the side. |
| [`pod_module_right.stl`](../pod_module_right.stl) | [Views](../media/parts/pod_module_right.png) | 1 | Right internal housing | The opposing box form. The open face and top projections are reversed relative to the left housing. |
| [`pod_guard_cover.stl`](../pod_guard_cover.stl) | [Views](../media/parts/pod_guard_cover.png) | 2 | Guard panel | A broad flat plate with two large scallops on one edge. Both instances share a name; neither is an exterior side shield. |
| [`pod_feed_pusher_left.stl`](../pod_feed_pusher_left.stl) | [Views](../media/parts/pod_feed_pusher_left.png) | 1 | Left slider form | A slender stem with a broad top and offset detail at the other end. Use the card to distinguish it from the right variant. |
| [`pod_feed_pusher_right.stl`](../pod_feed_pusher_right.stl) | [Views](../media/parts/pod_feed_pusher_right.png) | 1 | Right slider form | The opposing stem. Its offset details are handed relative to the left shape, although both look alike edge-on. |
| [`pod_feed_crank_left.stl`](../pod_feed_crank_left.stl) · **Review** | [Views](../media/parts/pod_feed_crank_left.png) | 1 | Left short arm | A small link with a wide circular opening and raised end. Its short silhouette separates it from the longer slide arm. |
| [`pod_feed_crank_right.stl`](../pod_feed_crank_right.stl) · **Review** | [Views](../media/parts/pod_feed_crank_right.png) | 1 | Right short arm | The matching short link. The raised end sits on the opposite side in the paired image. |
| [`slide_crank_left.stl`](../slide_crank_left.stl) | [Views](../media/parts/slide_crank_left.png) | 1 | Left long arm | An elongated flat arm with a circular end. The offset at its narrow tip is easier to see in the second view. |
| [`slide_crank_right.stl`](../slide_crank_right.stl) | [Views](../media/parts/slide_crank_right.png) | 1 | Right long arm | The companion long arm. Compare the direction of the end feature with the left card rather than judging by length alone. |

## Test and optional pieces

![Test and optional pieces — historical CAD renders](../media/test.png)

These three entries do not appear in the animation. A coupon is a small test shape used to inspect a feature separately. No measured coupon results are available.

| STL | Card | In display | Role | What to look for |
|---|---|---:|---|---|
| [`pan_mount_test_coupon.stl`](../pan_mount_test_coupon.stl) | [Views](../media/parts/pan_mount_test_coupon.png) | 0 | Mounting sample | A long rectangular frame with a large central window and smaller openings near the ends. It represents a local interface on the central hub. |
| [`foot_pad_stationary_optional.stl`](../foot_pad_stationary_optional.stl) | [Views](../media/parts/foot_pad_stationary_optional.png) | 0 | Optional pad | A low slab with rounded corners intended to represent the foot contact surface. Its outline is solid, unlike the two perforated test pieces. |
| [`fit_coupon.stl`](../fit_coupon.stl) | [Views](../media/parts/fit_coupon.png) | 0 | General fit sample | A flat test plate with multiple dissimilar openings. The mixed shapes distinguish it from the larger single window of the mounting sample. |

[Inspect the physical component examples →](COMPONENTS.md)
