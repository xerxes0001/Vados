# OVIS-1 · Illustrated part atlas

[Home](../README.md) · [Components](COMPONENTS.md) · [Printing](PRINTING.md) · [Motion](MOTION.md) · [Validation](VALIDATION.md)

![Open robot with labels for shells, shields, waist, frame, petals and tripod](../media/anatomy.png)

Each name below opens a **two-view card** rendered from that part’s actual mesh. A and B show opposite sides at the same elevation. The cards are scaled independently, so compare sizes using the [measurements](../data/exterior.csv), not the image widths. The left and right names follow the model, not the viewer’s screen.

The animation uses **20 distinct designs in 25 positions**. The petal and leg each appear three times and the guard cover twice. Three additional designs are test or optional pieces. Only the five exterior designs have downloadable STL files and the current [mesh review](VALIDATION.md).

## Exterior · seven visible covers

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

| Two-view card | Role | What to look for |
|---|---|---|
| [`tripod_core`](../media/parts/tripod_core.png) | Central support | An open, ring-topped hub with projecting supports. Its central opening distinguishes it from the solid-looking turntable. Physical mounting remains unchecked. |
| [`leg_stationary`](../media/parts/leg_stationary.png) | Tripod leg | An angular dark strut with a broader foot and an offset upper end. A petal hides most of it in the closed view. The animation keeps all three feet stationary. |
| [`turntable`](../media/parts/turntable.png) | Waist platform | A shallow circular plate with a stepped rim and small openings. It sits visually between the fixed centre and the moving body, largely concealed by the shell. |
| [`tilt_yoke`](../media/parts/tilt_yoke.png) | Upright frame | A tall upright on a round foot with a prominent opening near the top. It is distinct from the low, wide cradle. The animation does not demonstrate independent tilt. |
| [`cradle`](../media/parts/cradle.png) | Interior support frame | An open rectangular skeleton with crosspieces, upright tabs and long edges. In the assembled view, only fragments are visible through the side openings. |
| [`camera_mount`](../media/parts/camera_mount.png) | Camera carrier | A thin bar with short projecting tabs. This is the modelled carrier, not a camera or circuit board. The fixing points and clear field of view are unresolved. |

## Internal shapes

![Internal shapes — historical CAD renders](../media/internal.png)

These historical models give the open view its silhouette. The names describe the original CAD organisation. The animation moves these forms as groups; it does not simulate internal actuation.

| Two-view card | Role | What to look for |
|---|---|---|
| [`pod_module_left`](../media/parts/pod_module_left.png) | Left internal housing | A deep, open-sided box with a stepped top. Compare the offset projections to the right housing to identify the side. |
| [`pod_module_right`](../media/parts/pod_module_right.png) | Right internal housing | The opposing box form. The open face and top projections are reversed relative to the left housing. |
| [`pod_guard_cover`](../media/parts/pod_guard_cover.png) | Guard panel | A broad flat plate with two large scallops on one edge. Both instances share a name; neither is an exterior side shield. |
| [`pod_feed_pusher_left`](../media/parts/pod_feed_pusher_left.png) | Left slider form | A slender stem with a broad top and offset detail at the other end. Use the card to distinguish it from the right variant. |
| [`pod_feed_pusher_right`](../media/parts/pod_feed_pusher_right.png) | Right slider form | The opposing stem. Its offset details are handed relative to the left shape, although both look alike edge-on. |
| [`pod_feed_crank_left`](../media/parts/pod_feed_crank_left.png) | Left short arm | A small link with a wide circular opening and raised end. Its short silhouette separates it from the longer slide arm. |
| [`pod_feed_crank_right`](../media/parts/pod_feed_crank_right.png) | Right short arm | The matching short link. The raised end sits on the opposite side in the paired image. |
| [`slide_crank_left`](../media/parts/slide_crank_left.png) | Left long arm | An elongated flat arm with a circular end. The offset at its narrow tip is easier to see in the second view. |
| [`slide_crank_right`](../media/parts/slide_crank_right.png) | Right long arm | The companion long arm. Compare the direction of the end feature with the left card rather than judging by length alone. |

## Test and optional pieces

![Test and optional pieces — historical CAD renders](../media/test.png)

These three entries do not appear in the animation. A coupon is a small test shape used to inspect a feature separately. No measured coupon results are available.

| Two-view card | Role | What to look for |
|---|---|---|
| [`pan_mount_test_coupon`](../media/parts/pan_mount_test_coupon.png) | Mounting sample | A long rectangular frame with a large central window and smaller openings near the ends. It represents a local interface on the central hub. |
| [`foot_pad_stationary_optional`](../media/parts/foot_pad_stationary_optional.png) | Optional pad | A low slab with rounded corners intended to represent the foot contact surface. Its outline is solid, unlike the two perforated test pieces. |
| [`fit_coupon`](../media/parts/fit_coupon.png) | General fit sample | A flat test plate with multiple dissimilar openings. The mixed shapes distinguish it from the larger single window of the mounting sample. |

[Inspect the physical component examples →](COMPONENTS.md)
