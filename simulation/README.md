# OVIS-1 · Animation archive

[Robot handbook](../README.md) · [Original motion study](../docs/MOTION.md) · [Download all files as a ZIP](https://github.com/xerxes0001/Vados/archive/refs/heads/main.zip)

**Start with the [12-second twin-wheel display](twin-display.mp4).** The upper view shows the complete robot. The lower view uses the same animation clock to magnify the side panel. This is a non-firing visual concept.

For offline playback, extract the ZIP and open an HTML file from `simulation/` in your browser. Keep the MP4s beside the HTML files. The X-ray and gravity players need their companion videos. If GitHub shows source code, use **Download raw file**. You can also open any MP4 in a phone video player.

| Version | Player | Movies and images |
|---|---|---|
| Display · decorative wheels | [Offline HTML](twin-display.html) | [Preview](twin-display.mp4) · [Still](../media/twin-display.jpg) |
| Twin · two illustrated outcomes | [Interactive comparison](Vados-Twin.html) | [Full movie](Vados-Twin.mp4) · [Pod close-up](Vados-Twin-Pod.mp4) |
| Bounce · vertical rebound | [Adjustable demonstration](Vados-Bounce.html) | [Comparison](Vados-Bounce.mp4) |
| Gravity · single drop | [Synchronized comparison](Vados-Gravity.html) | [Full movie](Vados-Gravity.mp4) · [Gravity on](Vados-Gravity-Loop.mp4) · [Gravity off](Vados-Gravity-Off.mp4) |
| X-ray · earlier in-body view | [Chapter player](Vados-Xray.html) | [Full movie](Vados-Xray.mp4) · [Cutaway](Vados-Xray-Loop.mp4) |
| Inside · separate detail view | — | [Full movie](Vados-Inside.mp4) · [Close-up](Vados-Inside-Closeup.mp4) |
| Studio · 25 assembly positions | [Assembly and motion](Vados-Studio.html) | [Full movie](Vados-Studio.mp4) · [Wheel animation](Vados-Wheel.mp4) · [CAD reference](Vados-flywheel.png) |
| Original · stationary tripod | [Frame player](OVIS-1.html) | [Eight-second GIF](robot.gif) |

## What the comparisons show

- **Twin:** switch between two scripted paths. The player restarts at eight seconds so you can watch the same moment twice. Neither path predicts what physical hardware will do.
- **Bounce:** the slider sets an assumed share of vertical speed retained after impact. The model omits sideways motion and spin transfer.
- **Gravity:** disabling gravity stops the highlighted drop. The calculation ends at first contact; the rest is an illustration. The shortened 21-position sequence is a presentation edit.
- **X-ray:** the earlier animation moved the highlighted ball independently of the linkage. Freezing the linkage left its path unchanged across the 480-frame cutaway.

The [published quantities](../data/quantities.csv) still describe the original 25-position model. The illustrations do not establish physical fit or performance. See the [validation notes](../docs/VALIDATION.md) for the manufacturing status.
