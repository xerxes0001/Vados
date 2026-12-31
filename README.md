![Vados • OVIS-1 stationary tripod robot, open CAD pose](media/vados.png)

# Vados · OVIS-1

**A stationary tripod robot concept with a concealed rotating waist and two sliding side shields.** Follow the seam down the white shell. It turns with the upper body, but the three white covers below it stay planted. Those two movements explain most of the design.

[**Download the project ZIP**](https://github.com/xerxes0001/Vados/archive/refs/heads/main.zip) · [**Quantity sheet (PDF)**](data/quantity-sheet.pdf) · [**23-part atlas**](docs/PARTS.md) · [**Watch the animation**](simulation/robot.gif)

> [!IMPORTANT]
> **Will printing the 23 files give me a complete robot? No.** A printing service supplies separate plastic pieces. The CAD model uses **20 designs in 25 positions**. Three files are test or optional pieces. Hardware, electronics, assembly and control software are separate. Four meshes need review, and no physical build has established that the pieces fit together.

| What you want to do | Where to start |
|---|---|
| Get an estimate from a print shop | [One-page PDF](data/quantity-sheet.pdf) · [Editable CSV](data/quantities.csv) · [Message to send](#asking-a-print-shop-for-a-quote) |
| See why the STL files overlap | [Raw import versus positioned model](#why-the-files-overlap-in-a-viewer) |
| Find a part by shape or name | [Labelled view](#read-the-robot-from-the-ground-up) · [All 23 filenames](#all-23-parts) · [Two-view cards](docs/PARTS.md) |
| Identify the hardware | [What printing leaves out](#what-printing-leaves-out) · [26 inventory entries and photos](docs/COMPONENTS.md) |
| Study the movement | [Eight-second loop](#watch-the-three-movements) · [Offline player](https://github.com/xerxes0001/Vados/raw/refs/heads/main/simulation/OVIS-1.html) · [All animation versions](simulation/README.md) |
| Inspect a mesh | [Dimensions](#size-and-materials) · [Exterior print guide](docs/PRINTING.md) · [Results and unresolved issues](#what-has-been-checked) |

## Twin-wheel display preview

![OVIS-1 with a magnified closed display pod and two decorative wheels](media/twin-display.jpg)

[**Watch the 12-second clip**](simulation/twin-display.mp4) · [**Download the offline player**](https://github.com/xerxes0001/Vados/raw/refs/heads/main/simulation/twin-display.html)

Open the downloaded HTML file in a browser. Choose **Spin** to see both wheels, then drag the timeline to freeze the robot and the enlarged view together. The white dots mark rotation. This non-firing display is an illustrated overlay; the STL files and inventory describe the original model.

Find the Studio assembly, Inside, X-ray, gravity, rebound and twin-wheel comparisons in the [animation archive](simulation/README.md).

## From 23 files to 25 pieces

![The white upper body closed, side shields extended and body turned above the fixed feet](media/overview.png)

*Three poses of the same CAD model. The feet stay in place in all three. These are renders, not photos of a working prototype.*

An STL describes a shape. It has no field for “use three of these” or “put this one on the back leg.” The count only makes sense once you separate **unique files** from **positions in the model**.

| Group | Different files | Positions | What changes the count? |
|---|---:|---:|---|
| [Exterior](#exterior) | 5 | 7 | Three petals use one design. |
| [Base and frame](#base-and-frame) | 6 | 8 | Three tripod legs use one design. |
| [Internal parts](#internal-parts) | 9 | 10 | One guard design appears on both sides. |
| [Test and optional pieces](#test-and-optional-pieces) | 3 | 0 | Two samples and an optional pad stay out of the assembly. |
| **Total** | **23** | **25** | **20 designs appear in the model.** |

**If you order one of every file**, you get 23 pieces. Three are extras, so only 20 correspond to positions in the model. The remaining five positions are two more legs, two more petals and a second guard. Equivalently, the scene contains **17 single pieces + 3 legs + 3 petals + 2 guards = 25**.

There is one important complication: the historical CAD reflects the **left guard** from the right-hand geometry. The repository contains one [guard STL](pod_guard_cover.stl). The count of two describes the model; it does not establish whether two identical prints are interchangeable. [Compare the guard views](docs/PARTS.md#pod-guard-cover).

## Asking a print shop for a quote

[**Open the A4 quantity sheet**](data/quantity-sheet.pdf) · [**Download the PDF directly**](https://github.com/xerxes0001/Vados/raw/refs/heads/main/data/quantity-sheet.pdf) · [**Use the spreadsheet**](data/quantities.csv)

1. Download and extract the [project ZIP](https://github.com/xerxes0001/Vados/archive/refs/heads/main.zip). The 23 `.stl` files are at the top level of the extracted project folder. For a single file, open the filename below and choose **Download raw file**.
2. Attach the quantity sheet. The **Qty** column counts positions in the model. A zero means the part is absent from that model. A **Review** label means the mesh exceeded the digital volume comparison limit.
3. Ask for an itemised estimate. Separate material and machine time from support removal, surface finishing, delivery and any assembly service. Keep the test pieces separate so the estimate is easy to compare.

**Copy this into your quote request:**

> Please quote the attached OVIS-1 model as separate, labelled plastic pieces. Use the attached quantity sheet rather than one of each file. Read the supplied coordinates as millimetres at 100% scale. Please list any automatic mesh repair, change of scale or substitution before applying it. Quote the zero-quantity samples separately if requested. Please flag the mirrored guard and four parts marked Review. This is an estimate request only; please wait for confirmation before printing.

For a first **cosmetic sample**, the [exterior guide](docs/PRINTING.md#first-cosmetic-trial) compares the small but narrow-footed petal with the larger shell. Record the file, orientation, material, estimated time and actual result in the [trial log](data/print-log.csv). No machine-specific profile or G-code is supplied.

## Why the files overlap in a viewer

![Left: all 23 STLs imported at their saved coordinates intersect. Right: 25 instances placed in the closed CAD model with the tripod visible.](media/import-vs-model.png)

*Left: a fresh render of the 23 published files, one of each, without placement. Right: the arranged model used in the motion study. Colours and framing differ to make the overlap visible.*

Each part was exported **centred on its own X and Y bounds, with its lowest point at Z = 0**. That makes a single part easy to inspect. It also means that when a viewer preserves those coordinates, the centre of the tripod and the centre of the shell end up in the same place. Short pieces disappear inside taller ones. The two shells can look like nested bowls.

| What you see | What the viewer did | How to inspect it |
|---|---|---|
| One tangled object | Loaded all files at their saved origins | Hide all but one mesh, or open [one card](docs/PARTS.md#left-shell). |
| A tray of separated objects | Automatically arranged the files on a bed | Use this for individual inspection. The tray layout has no mechanical meaning. |
| Only one leg and one petal | Loaded one copy of each design | Compare with the [front and rear views](#front-and-rear). |
| A hole in the side of the shell | Displayed the shell without its separate shield | Compare the [left shell](docs/PARTS.md#left-shell) and [left shield](docs/PARTS.md#left-shield). |
| A small part looks as large as a shell | Fit each preview to the screen | Compare X × Y × Z in the atlas. The cards use independent scales. |

The ZIP contains individual meshes, stills and a rendered player. It does **not** include a positioned STEP assembly, editable CAD source or a free-orbit 3D scene. Use the [player](docs/MOTION.md) to see how the parts are arranged. Combining the overlapping objects into one mesh would preserve the wrong positions.

## Read the robot from the ground up

![Anatomy of the open pose: tripod, petal, concealed waist, frame, shields and shells](media/anatomy.png)

### The fixed tripod

Start at the three points of contact with the ground. A **leg** is the dark strut running up from each foot. A **petal** is the curved white skin in front of it. The legs meet at the **tripod core**, an open hub under the body. These seven pieces form the fixed group in the animation: one core, three legs and three petals. There is no walking cycle.

This distinction matters when identifying a loose piece. The large curved petal is more visible than the smaller leg, but the leg defines the stance. The optional foot pad is a third, much flatter shape. It is absent from the rendered model.

### The concealed waist

The top of the core has a ring. A shallow **turntable** represents the platform above that ring. In the animation, the core stays still while the platform and upper body turn together. The shell extends low enough to hide most of this boundary. Watching the seam against a fixed petal is easier than trying to see the platform itself.

The name *turntable* has caused confusion in older lists. It is a printed platform. The earlier large turntable bearing was retired. The separate **608ZZ** bearing in the component guide belongs to the left side of the **tilt** frame, higher up.

### The upper frame

The **yoke** is the tall upright with a circular opening. The **cradle** is the wider rectangular skeleton inside it. Their intended roles are different: the yoke defines the support around the tilt axis, while the cradle carries the inner group. The small **camera mount** represents a carrier on that group. It contains no sensor, lens or controller.

The current animation shows a pan and a lateral opening, not an independent tilt demonstration. The camera view is also unresolved: a clear-looking slot in the shell does not establish that the lens can see through it at every pose.

### The moving sides

The closed body looks like two continuous halves. In fact, four different white panels form the upper outline. The left and right **shells** meet at the centre seam. Each **shield** occupies a broad opening along one side. During the opening sequence the shields translate sideways with the internal side groups. The shell halves do not swing open like doors.

The dark boxes visible behind the shields are **pod housings**. The thin scalloped pieces are their **guard covers**. The smaller arms and slider shapes belong to the original internal concept. The animation moves these shapes as groups; it cannot establish that a linkage works or that a guard provides physical protection.

### Front and rear

![Front and rear CAD views showing two forward petals and the centred rear petal](media/front-rear.png)

The front has two narrow openings near the crown. The rear has a single petal directly below the centre seam. Looking straight at the front can hide that third leg behind the other two. **Left and right are model names** throughout the atlas, so the same part changes screen side when you walk around the model.

## All 23 parts

Select a **filename** for the STL viewer or the **role** for two rendered views, dimensions, material history and an explanation of how the piece relates to its neighbours. Counts refer to the model. **Review** links go to the measured discrepancy.

### Exterior

![Five exterior designs, including the separate side panels and leg cover](media/exterior.png)

| STL | Qty | Role and identification |
|---|---:|---|
| [shell_left.stl](shell_left.stl) | 1 | [Left body half](docs/PARTS.md#left-shell) · Forms one side of the crown and the centre seam. Follow the large opening on its flank. |
| [shell_right.stl](shell_right.stl) | 1 | [Right body half](docs/PARTS.md#right-shell) · Completes the dome. Its outside dimensions match the left closely, but the enclosed volumes differ. |
| [shield_left.stl](shield_left.stl) | 1 | [Left side panel](docs/PARTS.md#left-shield) · A bowed cover that fills the left opening when closed. |
| [shield_right.stl](shield_right.stl) | 1 | [Right side panel](docs/PARTS.md#right-shield) · Follows the opposite curve. Its outline separates from the shell during opening. |
| [petal.stl](petal.stl) | 3 | [Leg cover](docs/PARTS.md#leg-petal) · Tapers toward the foot and stays with the fixed tripod when the body turns. |

### Base and frame

![Tripod core, leg, turntable, yoke, cradle and camera carrier shown individually](media/structure.png)

| STL | Qty | Role and identification |
|---|---:|---|
| [tripod_core.stl](tripod_core.stl) | 1 | [Fixed hub](docs/PARTS.md#tripod-core) · The open centre and three surrounding supports distinguish it from the moving plate. |
| [leg_stationary.stl](leg_stationary.stl) | 3 | [Tripod strut](docs/PARTS.md#leg-stationary) · The angled member behind each petal ends in a broad foot. |
| [turntable.stl](turntable.stl) | 1 | [Waist platform](docs/PARTS.md#turntable) · Low plate that turns with the body above the fixed core. **[Review](docs/VALIDATION.md#additional-18-files)** |
| [tilt_yoke.stl](tilt_yoke.stl) | 1 | [Upright](docs/PARTS.md#tilt-yoke) · Defines the proposed tilt support above the platform. Look for the high circular opening. **[Review](docs/VALIDATION.md#additional-18-files)** |
| [cradle.stl](cradle.stl) | 1 | [Inner frame](docs/PARTS.md#cradle) · The open crosspieces and projecting shelves span the space behind the front shell. |
| [camera_mount.stl](camera_mount.stl) | 1 | [Camera carrier](docs/PARTS.md#camera-mount) · A thin plate with tabs. Board retention and the lens sightline still need evidence. |

### Internal parts

![Nine internal designs arranged in pairs around the single guard-cover design](media/internal.png)

The file names preserve the original CAD terminology. A **housing** encloses a space, a **cover** closes part of its outline, a **slider** represents a translating member and a **crank** is an arm associated with rotation. These are intended roles; the individual movements are not simulated in the player.

| STL | Qty | Role and identification |
|---|---:|---|
| [pod_module_left.stl](pod_module_left.stl) | 1 | [Left housing](docs/PARTS.md#pod-module-left) · The open box behind the left shield gives the side group its depth. |
| [pod_module_right.stl](pod_module_right.stl) | 1 | [Right housing](docs/PARTS.md#pod-module-right) · The opposite housing has reversed projections. Compare the top edges of the two cards. |
| [pod_guard_cover.stl](pod_guard_cover.stl) | 2 | [Outer guard panel](docs/PARTS.md#pod-guard-cover) · Flat with two scallops, unlike the curved white shield. One placement is reflected in CAD. |
| [pod_feed_pusher_left.stl](pod_feed_pusher_left.stl) | 1 | [Left slider](docs/PARTS.md#pod-feed-pusher-left) · A narrow stem with a wider end. Its offset detail identifies the side. |
| [pod_feed_pusher_right.stl](pod_feed_pusher_right.stl) | 1 | [Right slider](docs/PARTS.md#pod-feed-pusher-right) · Companion to the left slider. Compare the offset from the opposite view. |
| [pod_feed_crank_left.stl](pod_feed_crank_left.stl) | 1 | [Left short arm](docs/PARTS.md#pod-feed-crank-left) · A short link with a large circular opening and a raised end. **[Review](docs/VALIDATION.md#additional-18-files)** |
| [pod_feed_crank_right.stl](pod_feed_crank_right.stl) | 1 | [Right short arm](docs/PARTS.md#pod-feed-crank-right) · The corresponding raised detail is on the opposite side. **[Review](docs/VALIDATION.md#additional-18-files)** |
| [slide_crank_left.stl](slide_crank_left.stl) | 1 | [Left long arm](docs/PARTS.md#slide-crank-left) · Associated with the lateral movement concept. A long flat section distinguishes it from the short arm. |
| [slide_crank_right.stl](slide_crank_right.stl) | 1 | [Right long arm](docs/PARTS.md#slide-crank-right) · The other long link. Compare the offset at the tip rather than just its length. |

### Test and optional pieces

![Two fit samples and an optional foot pad, separate from the displayed robot](media/test.png)

| STL | Qty | Why the file exists |
|---|---:|---|
| [pan_mount_test_coupon.stl](pan_mount_test_coupon.stl) | 0 | [Mounting sample](docs/PARTS.md#pan-mount-test-coupon) · Isolates a local mounting feature so a mismatch can be investigated without a whole hub. |
| [fit_coupon.stl](fit_coupon.stl) | 0 | [General fit sample](docs/PARTS.md#fit-coupon) · Groups several different openings on one plate. A result on one opening does not validate an entire part. |
| [foot_pad_stationary_optional.stl](foot_pad_stationary_optional.stl) | 0 | [Optional contact pad](docs/PARTS.md#foot-pad-stationary-optional) · A thin slab representing an alternate foot contact surface. The rendered stance excludes it. |

## Size and materials

STL coordinates carry no unit label. The project interprets them as **millimetres at 100%**. Check one familiar part before comparing quotes. A shell should be 170 mm tall in the supplied orientation. That measurement is for a shell, not the height of the robot.

| File | X × Y × Z in mm | What the measurement tells you |
|---|---|---|
| Left shell | 65.69 × 140.89 × 170.00 | The tallest exterior piece. A brim or supports need additional room. |
| Left shield | 65.46 × 106.00 × 132.00 | The panel is shorter than the shell even though their X extents are close. |
| Petal | 20.08 × 73.37 × 86.00 | A narrow, tall piece. Its broad face can give a misleading impression of bed contact. |
| Stationary leg | 30.00 × 20.00 × 50.00 | The strut behind a petal is considerably shorter than the cosmetic cover. |
| Cradle | 140.00 × 81.00 × 116.00 | An open frame can occupy a large volume of bed space without filling that space with plastic. |

The historical material plan assigns **white PLA+** to the seven visible covers and the camera carrier, **PETG** to the other 17 model positions and both test coupons, and **TPU** to the optional pad. The colours in the pictures come from the renderer. Neither the colours nor the material labels establish heat resistance, stiffness or printing quality.

![Horizontal sections through each of the five exterior meshes](media/sections.png)

**How to read the sections.** Follow one row from left to right. The cyan outlines are intersections between a horizontal plane and the mesh at different heights. They show how the shape changes before any slicer chooses walls or supports. A closed outline can still be too narrow for the selected profile.

For example, the petal has about **34.14 mm²** of triangle area in the bed plane in its supplied orientation. The left shell has **281.93 mm²**. Those values describe the raw mesh. The actual first layer depends on placement and slicing. [See all five measurements and the inspection workflow](docs/PRINTING.md#measured-inventory).

## What printing leaves out

| Example hardware | What the printed shape contributes | What is still separate |
|---|---|---|
| Camera and processor | A carrier and openings in the body | A camera-equipped board, lens, connectors and secure retention. A generic ESP32 does not establish camera compatibility. |
| Actuators | Space and mounting geometry in the historical design | Actual servos, output hardware and measured case dimensions. A part family name alone does not establish fit. |
| Mechanical support | The tripod, turntable, yoke and cradle | Bearing, shafts, fasteners, washers and retainers. Clearance for access matters even if two solids do not overlap. |
| Controls and lighting | Exterior openings and planned internal space | Controller boards, LEDs, interface components, supports and cables. A rendered opening is not an installed indicator. |
| Power and protection | Space claimed in the concept | External supplies, connectors, fuses, isolation controls and evidence that protection works. |
| Internal hardware | The housings, guards and internal forms listed above | Motors, rotating hardware and driver electronics. **There is no standalone flywheel STL in this set.** |
| Balance and ground contact | The foot geometry and a provision for trim mass | Actual mass distribution, grip, retention and stability on a physical surface. |

| Mechanical examples | Electronics examples |
|---|---|
| ![Example small hobby servo](media/components/Micro_servo.jpg) | ![ESP32-S3 family example](media/components/ESP32-S3_on_paper.jpg) |
| A hobby servo has its own case, mounting ears and output. A print of the surrounding support contains none of these. | A processor module and a complete camera board have different outlines. The photo identifies a family, not a verified board revision. |

The photographs are reference examples. [See the sources and licences](docs/COMPONENTS.md#image-credits). The [component field guide](docs/COMPONENTS.md#reading-the-project-inventory) explains **S01–S26**, including the retired bearing entry, the difference between a camera board and a bare controller, and the small accessories that are easy to miss. The 26 entries are planning lines, not 26 individual purchases.

## Watch the three movements

![Eight-second rendered loop of the shield opening, body pan, illustrative BB overlay and return](simulation/robot.gif)

**[Download the interactive player](https://github.com/xerxes0001/Vados/raw/refs/heads/main/simulation/OVIS-1.html)** · [GIF only](simulation/robot.gif) · [Playback help and six-phase timeline](docs/MOTION.md)

Save the HTML and open it in a browser. It contains the frame images, so you can pause and scrub offline. If GitHub shows the HTML source, use **Download raw file**. The player has 80 timeline positions over eight seconds.

| Look at | Compare | What changes |
|---|---|---|
| Side openings | Frames 000 and 021 | **Slide:** the curved covers separate from the shell. The centre seam stays together. |
| Crown versus foot | Frames 022–043 | **Pan:** the upper group turns while the nearest leg cover stays in the same place. |
| Centre seam and side edges | Frames 060–079, then 000 | **Return and closure:** the body recentres first, then the shields close the side gaps. |

The enlarged BB in frames 044–059 is a graphic overlay. The sequence combines five corrected exterior meshes with earlier internal geometry. It illustrates poses; it does not simulate contacts, motors, independent tilt or projectile physics. The playback buttons affect only the images in the browser.

## What has been checked

| Question | Evidence | Result |
|---|---|---|
| Are all files accounted for? | [SHA-256 inventory](data/SHA256SUMS) | **23 STLs** with file hashes. |
| Are the meshes closed? | Mesh readback, orientation, connectivity and positive volume | **23 of 23** passed the basic checks. |
| Did the corresponding CAD solids reopen? | Individual source STEP readback | **23 of 23** reopened as valid single solids. Sources are outside this download. |
| How closely do the meshes match their solids? | [Five exterior measurements](data/exterior.csv) and [18 additional measurements](data/additional.csv) | **19 within 0.1%**, four outside. |
| What received the deeper review? | Bounds, triangle pairs and narrow-face checks | **Five exterior meshes**. The [detailed record](docs/VALIDATION.md#five-corrected-exterior-files) describes the limits. |
| Does a complete physical assembly work? | No documented physical build or powered test | **Unverified.** |

### Four files to review

| File | Volume difference from source solid |
|---|---:|
| [turntable.stl](turntable.stl) | −0.19967% |
| [tilt_yoke.stl](tilt_yoke.stl) | −0.11489% |
| [pod_feed_crank_left.stl](pod_feed_crank_left.stl) | −0.14609% |
| [pod_feed_crank_right.stl](pod_feed_crank_right.stl) | −0.14609% |

The comparison measures the difference in **enclosed volume** when a solid is converted into triangles. A negative number means the STL encloses less volume. This is not a percentage by which to enlarge the part: a small local feature can differ even if the total volume is almost identical.

The right shell illustrates why this matters. An earlier closed mesh differed from the source by about **−9.46%**. After a finer export the difference was about **−0.0201%**. Both meshes could look closed in a viewer. [Compare all five before-and-after results](docs/VALIDATION.md#five-corrected-exterior-files).

### What remains open

- **Fit and retention:** purchased servo cases, camera fastening, bearing and joint retention, and access behind the rear washer need physical evidence.
- **View and movement:** earlier checks found camera obstruction in two upper poses. Clear endpoints do not establish clearance throughout a movement.
- **Electronics:** board supports, plug clearance, cable movement, thermal behaviour and emergency isolation remain unverified. The legacy controller assumed a different layout.
- **Printed behaviour:** actual wall quality, support marks, strength, wear, balance and stability depend on a physical build. No print-service result has been recorded.

[Full validation record](docs/VALIDATION.md) · [Open engineering questions](docs/VALIDATION.md#open-engineering-questions) · [Blank print log](data/print-log.csv)

## Questions that come up at the printer

<details>
<summary><strong>Can I send the ZIP and ask for one of everything?</strong></summary>

Only if you want a sample of every design. For a quote matching the displayed model, send the [quantity sheet](data/quantity-sheet.pdf). It separates repeated designs, zero-count samples, the reflected guard and the four flagged exports.

</details>

<details>
<summary><strong>Does a green result in my slicer mean the pieces will fit?</strong></summary>

A slicer can find toolpaths for a single part without knowing the dimensions of the mating part, the hardware or the space needed for a connector. Save the profile and inspect the preview before comparing it to the [measured bounds](docs/PARTS.md).

</details>

<details>
<summary><strong>Why are there left and right files if the dimensions match?</strong></summary>

An overall box records only six extreme coordinates. It cannot tell you where an internal tab sits. The shell pair has nearly equal overall dimensions but different mesh volumes. Use the actual named files and compare their two-view cards.

</details>

<details>
<summary><strong>Can I verify my downloads offline?</strong></summary>

From the extracted folder containing the STLs, run `sha256sum -c data/SHA256SUMS` on Linux or `shasum -a 256 -c data/SHA256SUMS` on macOS. Expect 23 matches. A matching checksum confirms file identity, including for the four files marked Review. [More verification options](docs/VALIDATION.md#verify-a-download).

</details>

## Repository map

| Location | Contents |
|---|---|
| [Root STL index](#all-23-parts) | Individual meshes linked to their illustrated entries. |
| [docs/PARTS.md](docs/PARTS.md) | Two views per part, historical material, dimensions, role and nearby pieces. |
| [docs/COMPONENTS.md](docs/COMPONENTS.md) | Hardware photographs, planning inventory, retired items and gaps. |
| [docs/PRINTING.md](docs/PRINTING.md) | Cosmetic exterior preview, contact area, support concerns and finish assessment. |
| [docs/MOTION.md](docs/MOTION.md) | Playback controls, timeline, fixed and moving groups. |
| [docs/VALIDATION.md](docs/VALIDATION.md) | Conversion history, measurement method and unresolved engineering work. |
| [Data and print log](data/quantities.csv) | [A4 PDF](data/quantity-sheet.pdf), [CSV quantities](data/quantities.csv), measurements, checksums and trial record. |
| [Images and animation](media/overview.png) · [HTML player](simulation/OVIS-1.html) | Renders, individual cards, reference photos, GIF and offline playback. |

## Credits and licence

OVIS-1 is a stationary tripod CAD study by Indraneel Rananaware and OVIS-1 contributors. Project files are covered by the [MIT licence](LICENSE). The component photographs have [separate credits and licence terms](docs/COMPONENTS.md#image-credits). The model images and animation are CAD illustrations.

[Back to the overview](#vados--ovis-1) · [Download the quantity sheet](data/quantity-sheet.pdf) · [Explore the atlas](docs/PARTS.md)
