# OVIS-1 · Component field guide

[Home](../README.md) · [Part atlas](PARTS.md) · [Printing](PRINTING.md) · [Motion](MOTION.md) · [Validation](VALIDATION.md)

The [part atlas](PARTS.md) covers shapes modelled in CAD. This guide covers the electronics, purchased hardware, materials and accessories mentioned in the stationary design notes. The photographs show **examples of component families**, not parts purchased or installed for Vados. The design notes are a planning inventory, not a verified shopping list.

## Photo identification

| Motion | Mechanical support |
|---|---|
| ![Example small hobby servo](../media/components/Micro_servo.jpg) | ![Example radial ball bearing](../media/components/Ball_bearing.jpg) |
| **Hobby servo.** Look for the rectangular case, output boss and mounting ears. The moving surface you see is a separate CAD part. The servo photo does not establish travel, force or fit. | **Ball bearing.** The inner and outer rings allow relative rotation. The bearing is distinct from the broad circular platform in the atlas. This example illustrates the type, not its exact size or shielding. |

| Computing and sensing | Visual feedback |
|---|---|
| ![ESP32-S3 example photographed on paper](../media/components/ESP32-S3_on_paper.jpg) | ![Mini NeoPixel LED examples](../media/components/Mini_NeoPixel.jpg) |
| **ESP32-S3 family.** A processor, radio module and complete camera board are different levels of assembly. This photo identifies the chip family, not the camera board footprint. | **Addressable RGB LEDs.** A ring combines multiple pixels on a circular board. Its opening, outer diameter and connector still need separate checks. |

## Reading the project inventory

IDs follow the earlier stationary design notes. Several lines represent groups of accessories or alternative hardware.

| Reference | Item | Function and unresolved detail |
|---|---|---|
| S01 | Freenove ESP32-S3-WROOM camera board, FNK0085 family | Combines computing and imaging. Camera variants change the lens envelope. The carrier, cable clearance and field of view are unresolved. [Board reference](https://github.com/Freenove/Freenove_ESP32_S3_WROOM_Board) |
| S02–03 | Standard and micro hobby servos | Two size classes of position actuator. Case size, horn shape and output centre differ. The animation uses an artistic motion curve, not a measured response. |
| S04 | 608ZZ bearing | Supports the tilt axis on the left side of the upper frame (`tilt_yoke`). The waist uses a separate printed turntable on the `tripod_core` ring. Bearing retention, load capacity and wear remain unverified. |
| S05 | Large turntable bearing, retired | The open tripod concept omits the earlier large bearing. The part named `turntable` is a platform, not this retired component. |
| S06 | PCA9685 controller board | Provides multiple pulse outputs. The outline alone does not account for header height, plug access or board support. [Example board photo](https://www.adafruit.com/product/815) |
| S07 | Addressable LED ring | Intended for a visible status cue. The photographed pixels above are examples, not the complete ring. [Example ring photo](https://www.adafruit.com/product/1463) |
| S08 | Logic-level buffer | An interface component for digital signals. Bare ICs and breakout boards have different footprints. |
| S09–10 | External power and USB accessories | Cable bends, strain relief, available space and thermal behaviour remain unknown. |
| S11–14 | Protection and isolation controls | Fuse hardware, a latching stop, a relay and a key or toggle control were identified. There is no tested emergency-isolation system. |
| S15–16 | Capacitors, connectors and small passives | Plug bodies and access for fingers or tools are easy to miss in a simplified block model. |
| S17 | External pushbutton | A historical control entry, unrelated to the on-screen playback buttons. The viewer has no device connection. |
| S18–19 | White PLA+ and PETG | The proposed appearance used white filament on the exterior and a contrasting structure inside. Colour in the renders is simulated. See [print inspection](PRINTING.md). |
| S20 | Fasteners, pins, flexible items and pads | Small hardware affects spacing, service access and loads. The grouped entry does not establish quantities or a tested fastening scheme. |
| S21–25 | Historical motor, rotating parts, drive electronics and power accessories | These entries belong to the unverified internal subsystem. The motion study uses a graphic overlay and does not depend on this hardware. |
| S26 | Trim mass | A balance provision in the old design. A CAD mass estimate cannot establish stability on an actual surface. |

## Distinguishing a model from a component

![Historical frame models and camera carrier](../media/structure.png)

- **Camera carrier vs camera:** the thin plate represents support geometry. It has no image sensor. A clear opening in one pose says little about the full field of view.
- **Leg vs petal vs pad:** the dark leg defines the stance, the white petal covers it and the optional pad is a separate contact surface. The pad is absent from the animation.
- **Turntable vs tripod core:** the plate moves with the upper body. The open hub stays fixed. The hidden interface needs retention and clearance evidence.

## Photo record for a future build

For each actual component, record the part number and revision, a top view with a scale, a side view showing protrusions and a close-up of the connector area. For a printed cover, pair the visible face with a photo of its underside and note the STL checksum in the [trial log](../data/print-log.csv).

## Image credits

The following Wikimedia Commons photographs were resized and re-encoded as JPEGs. Each copy remains under its linked Creative Commons Attribution–ShareAlike license. Follow the source links for the originals and their history.

| Original | Creator | License |
|---|---|---|
| [Micro servo](https://commons.wikimedia.org/wiki/File:Micro_servo.jpg) | oomlout | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) |
| [Ball bearing](https://commons.wikimedia.org/wiki/File:Ball_bearing.jpg) | Solaris2006 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| [ESP32-S3 on paper](https://commons.wikimedia.org/wiki/File:ESP32-S3_on_paper.jpg) | VectorVoyager | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| [Mini NeoPixel](https://commons.wikimedia.org/wiki/File:Mini_NeoPixel.jpg) | Tristan Robitaille | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |

The [project license](../LICENSE) does not grant rights to third-party photographs. Part cards, [front and rear views](../media/front-rear.png), assembly images, sections and playback frames are digital illustrations derived from the project meshes.
