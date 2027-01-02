"""Blender animation script.

Run headless:
    blender -b --python scripts/animation.py -- --frames 60 --out renders

Builds a simple scene (ground plane, light, camera and a bouncing cube)
and renders the frames as PNG images into the output folder.
"""

import argparse
import math
import os
import sys

import bpy


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", type=int, default=60)
    parser.add_argument("--out", type=str, default="renders")
    parser.add_argument("--res", type=int, default=720)
    return parser.parse_args(argv)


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
    try:
        scene.render.engine = "BLENDER_EEVEE"
    except TypeError:  # Blender 4.2-4.5 use a different name for EEVEE
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = os.path.join(out_dir, "frame_")


def main():
    args = parse_args()
    out_dir = os.path.abspath(args.out)
    os.makedirs(out_dir, exist_ok=True)

    clear_scene()
    make_ground()
    cube = make_cube()
    add_light_and_camera()
    animate_cube(cube, args.frames)
    setup_render(args.res, out_dir)

    bpy.ops.render.render(animation=True)
    print(f"Rendered {args.frames} frames to {out_dir}")


if __name__ == "__main__":
    main()
