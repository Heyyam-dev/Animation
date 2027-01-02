"""Turn the PNG frames rendered by animation.py into an MP4 video.

python scripts/make_video.py --in renders --fps 24 --out output/animation.mp4
"""

import argparse
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

FRAME_NAME = re.compile(r"frame_(\d{4})\.png")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def parse_args():
    parser = argparse.ArgumentParser(description="Turn numbered PNG frames into an MP4 video.")
    parser.add_argument("--in", dest="frames_dir", type=Path, default=Path("renders"))
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--out", type=Path, default=Path("output/animation.mp4"))
    return parser.parse_args()


def find_frames(frames_dir):
    """Return the frames in order; they must be numbered 1..N without gaps."""
    frames = sorted(p for p in frames_dir.glob("frame_*.png") if FRAME_NAME.fullmatch(p.name))
    if not frames:
        sys.exit(f"Error: no frames found in {frames_dir}.")
    for number, frame in enumerate(frames, start=1):
        if frame.name != f"frame_{number:04d}.png":
            sys.exit(f"Error: frame_{number:04d}.png is missing.")
    return frames


def png_size(path):
    """Read width and height from the PNG header without decoding the image."""
    with path.open("rb") as file:
        header = file.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        sys.exit(f"Error: {path.name} is not a PNG file.")
    return struct.unpack(">II", header[16:24])


def check_sizes(frames):
    """All frames must share one size, and H.264 needs even dimensions."""
    width, height = png_size(frames[0])
    if width % 2 or height % 2:
        sys.exit(f"Error: size is {width}x{height}; width and height must be even.")
    for frame in frames[1:]:
        if png_size(frame) != (width, height):
            sys.exit(f"Error: {frame.name} is not {width}x{height}.")


def build_command(ffmpeg, frames_dir, fps, out):
    return [
        ffmpeg,
        "-y",
        "-framerate",
        str(fps),
        "-start_number",
        "1",
        "-i",
        str(frames_dir / "frame_%04d.png"),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        str(out),
    ]


def main():
    args = parse_args()
    if args.fps <= 0:
        sys.exit("Error: FPS must be a positive number.")

    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        sys.exit("Error: FFmpeg not found. Install it and add it to PATH.")

    frames = find_frames(args.frames_dir)
    check_sizes(frames)
    args.out.parent.mkdir(parents=True, exist_ok=True)

    result = subprocess.run(build_command(ffmpeg, args.frames_dir, args.fps, args.out))
    if result.returncode != 0:
        sys.exit(f"Error: FFmpeg exited with code {result.returncode}.")
    print(f"Video ready: {args.out} ({len(frames)} frames, {args.fps} FPS)")


if __name__ == "__main__":
    main()
