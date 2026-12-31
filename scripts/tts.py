"""Text-to-speech tool: turns written text into a WAV audio file.

Uses the offline eSpeak NG engine, so no internet or API key is needed.
Install it first (Debian/Ubuntu):

    sudo apt-get install espeak-ng

Examples:
    python3 scripts/tts.py --text "Salam, dünya!" --out renders/speech.wav
    python3 scripts/tts.py --file script.txt --voice az --speed 150 --out renders/speech.wav
"""

import argparse
import os
import shutil
import subprocess
import sys


def parse_args():
    parser = argparse.ArgumentParser(description="Convert text to a WAV file.")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--text", type=str, help="text to speak")
    source.add_argument("--file", type=str, help="UTF-8 text file to speak")
    parser.add_argument("--voice", type=str, default="az",
                        help="eSpeak voice, e.g. az, tr, en-us (default: az)")
    parser.add_argument("--speed", type=int, default=150,
                        help="words per minute (default: 150)")
    parser.add_argument("--pitch", type=int, default=50,
                        help="pitch 0-99 (default: 50)")
    parser.add_argument("--out", type=str, default="renders/speech.wav",
                        help="output WAV path (default: renders/speech.wav)")
    return parser.parse_args()


def read_text(args):
    if args.text is not None:
        return args.text.strip()
    with open(args.file, "r", encoding="utf-8") as f:
        return f.read().strip()


def synthesize(text, voice, speed, pitch, out_path):
    engine = shutil.which("espeak-ng")
    if engine is None:
        sys.exit("espeak-ng is not installed. Run: sudo apt-get install espeak-ng")
    if not text:
        sys.exit("No text to speak.")

    out_dir = os.path.dirname(os.path.abspath(out_path))
    os.makedirs(out_dir, exist_ok=True)

    # Pass the text on stdin so it never gets parsed as a command-line option.
    subprocess.run(
        [engine, "-v", voice, "-s", str(speed), "-p", str(pitch),
         "-w", out_path, "--stdin"],
        input=text, text=True, check=True,
    )


def main():
    args = parse_args()
    text = read_text(args)
    synthesize(text, args.voice, args.speed, args.pitch, args.out)
    print(f"Wrote speech to {os.path.abspath(args.out)}")


if __name__ == "__main__":
    main()
