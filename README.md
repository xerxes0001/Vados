# Vados · OVIS-1

**A white, three-legged robot concept with a stationary base, a concealed rotating waist and two retracting side covers.**

![OVIS-1 closed, shields out and body turned](media/overview.png)

[**Watch the animation**](simulation/robot.gif) · [**Explore all 23 parts**](docs/PARTS.md) · [**Preview a print**](docs/PRINTING.md) · [**Check the measurements**](docs/VALIDATION.md)

## See it move

![Eight-second CAD animation showing deployment, pan, illustrative BB effect and closure](simulation/robot.gif)

Follow the white cover on the nearest leg. It stays in place while the seam on the upper body sweeps from side to side. The large openings visible in the shell files are where the separate shields sit when closed.

**[Download the interactive player](https://github.com/xerxes0001/Vados/raw/refs/heads/main/simulation/OVIS-1.html)** and open the saved HTML in a browser. Pause, scrub through 80 frames or jump between six phases. The frames are embedded for offline use. [Playback help and frame guide →](docs/MOTION.md)

> **Project status:** The animation combines the five corrected exterior meshes with earlier internal models. The BB is a visual effect. The five meshes passed digital checks against their source solids. There is no verified physical build or working hardware demonstration.

## Find your way around

| I want to… | Open | What you’ll find |
|---|---|---|
| Identify a surface | [Part atlas](docs/PARTS.md) | Labelled assembly, four contact sheets and two views of each of 23 designs |
| Identify the electronics and hardware | [Component guide](docs/COMPONENTS.md) | Reference photographs, component roles, material notes and missing measurements |
| Compare the closed and open poses | [Motion study](docs/MOTION.md) | Frame numbers, controls, visual reference and how to read the movement |
| Prepare a cosmetic print | [Printing and inspection](docs/PRINTING.md) | Cross-sections, bed contact, support review, finishing and a [blank trial log](data/print-log.csv) |
| Check a download | [Validation record](docs/VALIDATION.md) | Mesh statistics, checksums, previous errors and open engineering questions |

## The five exterior files

![The two body halves, two lateral shields and one repeated petal design](media/exterior.png)

Select a filename for GitHub’s STL viewer, or select **Views** to compare opposite sides without loading the mesh. Use **Download raw file** to save an STL. Dimensions are in millimetres in the supplied orientation.

| STL | In the assembly | X × Y × Z (mm) | Detail |
|---|---:|---|---|
| [shell_left.stl](shell_left.stl) | 1 | 65.69 × 140.89 × 170.00 | [Views](media/parts/shell_left.png) |
| [shell_right.stl](shell_right.stl) | 1 | 65.69 × 140.89 × 170.00 | [Views](media/parts/shell_right.png) |
| [shield_left.stl](shield_left.stl) | 1 | 65.46 × 106.00 × 132.00 | [Views](media/parts/shield_left.png) |
| [shield_right.stl](shield_right.stl) | 1 | 65.46 × 106.00 × 132.00 | [Views](media/parts/shield_right.png) |
| [petal.stl](petal.stl) | 3 | 20.08 × 73.37 × 86.00 | [Views](media/parts/petal.png) |

Five files represent **seven covers**. The handed panels are distinct; only the leg petal repeats. These files alone do not form a freestanding robot. The other 18 designs are documented as historical references in the atlas.

Each published STL is a single closed mesh. The largest absolute volume difference from its source STEP solid was approximately **0.0201%**. That compares digital volumes, not the fit between printed pieces. The [validation record](docs/VALIDATION.md) explains the narrow triangles and outstanding tests.

[Measurements CSV](data/exterior.csv) · [SHA-256 checksums](data/SHA256SUMS) · [Project license](LICENSE) · [Image sources and licenses](docs/COMPONENTS.md#image-credits)
