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

- `scripts/tts.py` converts written text into a WAV file using the offline eSpeak NG engine (no internet or API key needed). Install it once with `sudo apt-get install espeak-ng`.

```bash
python3 scripts/tts.py --text "Salam, dünya!" --out renders/speech.wav
python3 scripts/tts.py --file script.txt --voice az --speed 150 --out renders/speech.wav
```

Options:
- `--text` or `--file`: the text to speak (one is required)
- `--voice`: eSpeak voice, e.g. `az` (Azerbaijani), `tr`, `en-us` (default: `az`)
- `--speed`: words per minute (default: 150)
- `--pitch`: pitch from 0 to 99 (default: 50)
- `--out`: output WAV path (default: `renders/speech.wav`)
