# CLAUDE.md

Project notes for Claude Code. Read this first. Keep steps small and stop at the marked checkpoints.

## Project

A Blender animation built with Python. A cube bounces and spins over a ground plane, lit by a sun and a fill light, and is rendered frame by frame to PNG files.

Repository: `Heyyam-dev/Animation`. Work branch: `claude/adoring-cannon-q5z7vp`.

## Layout

- `scripts/animation.py`: the whole scene. It builds the ground, cube, lights, world and camera, keyframes the cube, and renders PNGs.
- `README.md`: usage and options.
- `.gitignore`: currently empty.

## How to run

```bash
blender -b --python scripts/animation.py -- --frames 60 --res 720 --out renders
```

Options: `--frames` (default 60), `--res` (default 720), `--out` (default `renders`).

Requires Blender 4.0 or later. The script imports `bpy`, so it only runs inside Blender, not with plain `python`.

## Status

### Done
- Scene script written: ground, bouncing cube, sun and area lights, sky-blue world, tracking camera.
- Cube animation: three bounces plus a full Z spin over the frame range.
- Render setup: EEVEE engine, square resolution from `--res`, PNG output.
- README written in English with run instructions and options.

### Not done (TODO)
- The script has never been run. Blender is not installed in the current container, so nothing has been rendered or checked.
- Verify the render engine name. `BLENDER_EEVEE` may not be valid on Blender 4.2+, where the engine was renamed to `BLENDER_EEVEE_NEXT`. Test on the Blender version in use.
- Add the scene diagram, scene description and gallery sections in README (currently placeholders).
- Fill `.gitignore` (for example `renders/`) so rendered output is not committed.
- Consider a short check that the frame count and output file names are correct after a run.

## Working rules

- Do one step at a time and report the result before the next.
- Commit or push only when asked.
- Do not create a pull request unless asked.
- If Blender is needed and missing, ask before installing it, or install it only for the current session.
- Stop and ask if a step needs something outside this repository.
