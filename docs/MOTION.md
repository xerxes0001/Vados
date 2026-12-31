# OVIS-1 · Motion study

[Home](../README.md) · [Part atlas](PARTS.md) · [Components](COMPONENTS.md) · [Printing](PRINTING.md) · [Validation](VALIDATION.md)

![Closed body, shields deployed and turned body on a stationary tripod](../media/overview.png)

## Watch or step through the sequence

The timing below refers to the original eight-second loop. For the longer movies and the new side-pod preview, see the [animation archive](../simulation/README.md).

- **On GitHub:** [Open the looping GIF](../simulation/robot.gif). The complete loop lasts eight seconds.
- **On a phone or computer:** [Download OVIS-1.html](https://github.com/xerxes0001/Vados/raw/refs/heads/main/simulation/OVIS-1.html). Open the saved file in a browser with JavaScript and WebP support. If GitHub displays source text, use **Download raw file** on the [file page](../simulation/OVIS-1.html). No server or package install is needed for playback.
- **For a still comparison:** pause and drag the timeline. The arrows step one frame at a time, including across the loop boundary. Select a phase to play from its first frame. With reduced motion enabled the player starts paused. The GIF link inside the player needs a connection.

## Six phases

The clock uses zero-based frames at 10 frames per second. These times describe the edit, not the speed of hardware.

| Time | Frames | What to watch |
|---|---|---|
| 0.0–0.8 s | 000–007 | **Closed.** Follow the central seam upwards and find the outlines of the lateral covers. |
| 0.8–2.2 s | 008–021 | **Open.** Both side covers move outward. The white centre panels stay with the upper body. |
| 2.2–4.4 s | 022–043 | **Pan.** The upper assembly turns one way and then the other. Compare the crown openings to the nearest petal. |
| 4.4–6.0 s | 044–059 | **Visual effect.** An enlarged BB is drawn over the held pose in illustrative slow motion. **Replay shot** returns to frame 044. |
| 6.0–6.6 s | 060–065 | **Return.** The centre seam returns to its starting angle while the covers remain open. |
| 6.6–8.0 s | 066–079 | **Close.** The covers return to the sides. Step from 079 to 000 to compare the loop endpoints. |

![Anatomy of the deployed pose](../media/anatomy.png)

## How the image was made

The renderer placed 25 mesh instances in a common scene. Seven fixed instances represent the hub, three legs and three petals. The other 18 move with the upper body. The side groups also move laterally. The camera stays fixed and the motion eases in and out between poses. The assembly includes 20 distinct designs; the two test coupons and optional foot pad appear only in the [atlas](PARTS.md).

The player uses 80 timeline positions with embedded WebP stills. Repeated images share data. A GIF decoder may report fewer images because identical poses can be held for longer. Compare **total duration**, not the number of GIF images.

This is a rendered sequence. There is no collision solver, motor feedback, projectile physics, working firing mechanism or hardware connection. A gap that looks clear from this camera may hide an interference on the far side. See the [open engineering questions](VALIDATION.md#open-engineering-questions).

## Front and rear views

![Closed CAD assembly from the front with two flanking petals and from the rear with one centred petal](../media/front-rear.png)

These renders show the same closed pose from opposite sides. Look for the two narrow openings near the crown in the front view. From behind, the centre seam lines up with the single rear petal. The camera moved between these views; the tripod did not turn. [Image credits](COMPONENTS.md#image-credits)
