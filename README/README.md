# Animation

A Blender animation built with Python. A cube bounces and spins over a ground plane, lit by a sun and fill light, and is rendered frame by frame to PNG images.

## Scene Diagram

<!-- Diagram will be added here -->

_The diagram is still in progress._

## Scene Description

<!-- Scene description will be added here -->

_The scene description has not been added yet._

## Gallery

<!-- Images will be added here -->

## Scripts

- `scripts/animation.py` builds the scene (ground, lights, camera and cube), animates the cube's bounce and rotation, and renders the frames as PNG files.

### Running the script

```bash
blender -b --python scripts/animation.py -- --frames 60 --res 720 --out renders
```

Options:
- `--frames`: number of frames (default: 60)
- `--res`: square render size in pixels (default: 720)
- `--out`: output folder (default: `renders`)

Requires Blender 4.0 or later.

## Contributing

Formatting, naming and language rules are in [docs/STYLE.md](../docs/STYLE.md).
