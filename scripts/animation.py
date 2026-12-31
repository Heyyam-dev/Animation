"""Blender animation script.

Run headless:
    blender -b --python scripts/animation.py -- --frames 60 --out renders

Builds a simple scene (ground plane, light, camera and a bouncing cube)
and renders the frames as PNG images into the output folder.

Optional speech (text-to-speech via scripts/tts.py, needs espeak-ng):
    blender -b --python scripts/animation.py -- --frames 60 --out renders \
        --speech "Salam, dünya!" --speech-frame 10

The speech is added as a sound strip starting at --speech-frame, and a
video with the frames and the speech synced is written to
<out>/animation_with_speech.mp4 (needs ffmpeg).
"""

import argparse
import math
import os
import shutil
import subprocess
import sys
import wave

import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
FPS = 24


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", type=int, default=60)
    parser.add_argument("--out", type=str, default="renders")
    parser.add_argument("--res", type=int, default=720)
    parser.add_argument("--speech", type=str, default=None,
                        help="text to speak over the animation")
    parser.add_argument("--speech-file", type=str, default=None,
                        help="UTF-8 text file to speak over the animation")
    parser.add_argument("--speech-frame", type=int, default=1,
                        help="frame where the speech starts (default: 1)")
    parser.add_argument("--voice", type=str, default="az",
                        help="eSpeak voice for the speech (default: az)")
    args = parser.parse_args(argv)
    if args.speech and args.speech_file:
        parser.error("use only one of --speech or --speech-file")
    if args.speech_frame < 1:
        parser.error("--speech-frame must be 1 or more")
    return args


def get_speech_text(args):
    if args.speech_file:
        with open(args.speech_file, "r", encoding="utf-8") as f:
            return f.read().strip()
    return (args.speech or "").strip()


def make_speech_file(text, voice, out_dir):
    """Turn the text into a WAV file with scripts/tts.py."""
    sys.path.insert(0, SCRIPT_DIR)
    from tts import synthesize

    wav_path = os.path.join(out_dir, "speech.wav")
    synthesize(text, voice, 150, 50, wav_path)
    return wav_path


def add_speech_strip(wav_path, start_frame):
    """Put the speech on the timeline as a sound strip."""
    scene = bpy.context.scene
    scene.sequence_editor_create()
    editor = scene.sequence_editor
    # Blender 5 renamed SequenceEditor.sequences to .strips.
    strips = editor.strips if hasattr(editor, "strips") else editor.sequences
    strips.new_sound(name="Speech", filepath=wav_path, channel=1, frame_start=start_frame)


def mux_speech_video(out_dir, frames, wav_path, start_frame):
    """Combine the PNG frames and the speech into one MP4, synced by frame."""
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        print("ffmpeg not found: skipping the video with speech.")
        return

    with wave.open(wav_path, "rb") as w:
        speech_seconds = w.getnframes() / w.getframerate()
    video_seconds = frames / FPS
    delay_ms = int((start_frame - 1) / FPS * 1000)
    if delay_ms / 1000 + speech_seconds > video_seconds:
        print(f"Warning: speech is longer than the animation; it will be cut off "
              f"({speech_seconds:.1f}s speech from second {delay_ms / 1000:.1f}, "
              f"video is {video_seconds:.1f}s).")

    video_path = os.path.join(out_dir, "animation_with_speech.mp4")
    subprocess.run(
        [ffmpeg, "-y", "-loglevel", "error",
         "-framerate", str(FPS), "-start_number", "1",
         "-i", os.path.join(out_dir, "frame_%04d.png"),
         "-i", wav_path,
         "-filter_complex", f"[1:a]adelay={delay_ms}|{delay_ms},apad[a]",
         "-map", "0:v", "-map", "[a]",
         "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-shortest", video_path],
        check=True,
    )
    print(f"Wrote video with speech to {video_path}")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_ground():
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "Ground"
    ground.data.materials.append(make_material("GroundMat", (0.8, 0.8, 0.8)))
    return ground


def make_cube():
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 1))
    cube = bpy.context.active_object
    cube.name = "BouncingCube"
    cube.data.materials.append(make_material("CubeMat", (1.0, 0.4, 0.1)))
    return cube


def make_material(name, color):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    return mat


def add_light_and_camera():
    bpy.ops.object.light_add(type="SUN", location=(4, -4, 8))
    sun = bpy.context.active_object
    sun.data.energy = 3.0

    bpy.ops.object.light_add(type="AREA", location=(-6, 6, 5))
    fill = bpy.context.active_object
    fill.data.energy = 300.0
    fill.data.size = 6.0

    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.6, 0.75, 0.95, 1.0)
    bpy.context.scene.world = world

    bpy.ops.object.empty_add(location=(0, 0, 1.5))
    target = bpy.context.active_object
    target.name = "CameraTarget"

    bpy.ops.object.camera_add(location=(7, -9, 4.5))
    camera = bpy.context.active_object
    track = camera.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    bpy.context.scene.camera = camera


def animate_cube(cube, frames):
    """Bounce the cube up and down while it spins around Z."""
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = frames

    height = 3.0
    bounces = 3
    for frame in range(1, frames + 1):
        t = (frame - 1) / max(frames - 1, 1)
        # Parabolic bounces: |sin| gives a repeating arc with a flat contact at the ground.
        z = 0.5 + height * abs(math.sin(math.pi * bounces * t)) * (1 - t * 0.5)
        cube.location.z = z
        cube.keyframe_insert(data_path="location", index=2, frame=frame)

        cube.rotation_euler.z = 2 * math.pi * t
        cube.keyframe_insert(data_path="rotation_euler", index=2, frame=frame)


def setup_render(res, out_dir):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.image_settings.file_format = "PNG"
    scene.render.fps = FPS
    scene.render.filepath = os.path.join(out_dir, "frame_")


def main():
    args = parse_args()
    out_dir = os.path.abspath(args.out)
    os.makedirs(out_dir, exist_ok=True)

    speech_text = get_speech_text(args)
    speech_wav = None
    if speech_text:
        speech_wav = make_speech_file(speech_text, args.voice, out_dir)

    clear_scene()
    make_ground()
    cube = make_cube()
    add_light_and_camera()
    animate_cube(cube, args.frames)
    setup_render(args.res, out_dir)

    if speech_wav:
        add_speech_strip(speech_wav, args.speech_frame)

    bpy.ops.render.render(animation=True)
    print(f"Rendered {args.frames} frames to {out_dir}")

    if speech_wav:
        mux_speech_video(out_dir, args.frames, speech_wav, args.speech_frame)


if __name__ == "__main__":
    main()
