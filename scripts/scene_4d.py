"""4D scene from the reference photo (see Plan.md).

Run headless:
    blender -b --python scripts/scene_4d.py -- --frames 90 --res 720 --out renders_4d

Builds a stylized version of the photo's composition: concrete steps, a door
with blue lower panels, a weathered wall, ground, a seated generic figure in
camouflage-like colors, and a cap held in one hand. Over time the camera
dollies in and orbits slightly, the cap is raised and lowered, and the sun
strengthens. The figure is a generic shape, not a likeness of any person.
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
    parser.add_argument("--frames", type=int, default=90)
    parser.add_argument("--res", type=int, default=720)
    parser.add_argument("--out", type=str, default="renders_4d")
    return parser.parse_args(argv)


def make_material(name, color, roughness=0.8):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def box(name, size, location, mat, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    obj.data.materials.append(mat)
    return obj


def cylinder(name, radius, depth, location, mat, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth,
                                        location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def sphere(name, radius, location, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def make_environment():
    concrete = make_material("Concrete", (0.62, 0.60, 0.56), 0.95)
    dirt = make_material("Dirt", (0.35, 0.30, 0.22), 1.0)
    wall_mat = make_material("Wall", (0.80, 0.78, 0.72), 0.9)
    frame_mat = make_material("DoorFrame", (0.95, 0.95, 0.95), 0.5)
    blue_mat = make_material("DoorBlue", (0.15, 0.45, 0.85), 0.4)
    glass_mat = make_material("DoorGlass", (0.25, 0.30, 0.35), 0.1)

    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "Ground"
    ground.data.materials.append(dirt)

    # Wall behind the scene
    box("Wall", (6, 0.3, 3), (0, 2.2, 1.5), wall_mat)

    # Door frame and panels
    box("DoorFrame", (1.6, 0.08, 2.4), (-1.0, 2.0, 1.2), frame_mat)
    box("DoorBluePanel", (1.4, 0.05, 1.0), (-1.0, 1.92, 0.6), blue_mat)
    box("DoorGlassPanel", (1.4, 0.05, 1.0), (-1.0, 1.92, 1.9), glass_mat)

    # Steps (three concrete blocks, rising toward the door)
    box("Step1", (2.4, 1.0, 0.15), (0.0, 1.4, 0.075), concrete)
    box("Step2", (2.4, 0.7, 0.30), (0.0, 1.05, 0.15), concrete)
    box("Step3", (2.4, 0.4, 0.45), (0.0, 0.7, 0.225), concrete)


def make_figure():
    """Seated generic figure on the steps. Returns the arm pivot to animate."""
    uniform = make_material("Camo", (0.35, 0.40, 0.25), 0.9)
    boot = make_material("Boot", (0.05, 0.05, 0.05), 0.6)
    skin = make_material("Skin", (0.80, 0.60, 0.45), 0.6)
    cap_mat = make_material("Cap", (0.10, 0.18, 0.12), 0.8)

    # Seated on the top step (y ~ 0.4, z ~ 0.45 + offset)
    base = (0.2, 0.5, 0.45)
    box("Torso", (0.5, 0.3, 0.65), (base[0], base[1], base[2] + 0.55), uniform)
    sphere("Head", 0.16, (base[0], base[1], base[2] + 1.05), skin)
    box("Thigh", (0.3, 0.8, 0.28), (base[0], base[1] + 0.4, base[2] + 0.2), uniform)
    box("Shin", (0.28, 0.6, 0.28), (base[0], base[1] + 0.95, base[2] - 0.15), uniform)
    box("BootL", (0.26, 0.4, 0.3), (base[0] - 0.2, base[1] + 1.0, base[2] - 0.45), boot)
    box("BootR", (0.26, 0.4, 0.3), (base[0] + 0.2, base[1] + 1.0, base[2] - 0.45), boot)
    box("ArmL", (0.14, 0.14, 0.55), (base[0] - 0.36, base[1] + 0.05, base[2] + 0.45), uniform,
        rotation=(math.radians(-20), 0, 0))

    # Right arm pivots at the shoulder so the cap can be raised and lowered
    pivot_loc = (base[0] + 0.36, base[1] + 0.05, base[2] + 0.85)
    bpy.ops.object.empty_add(location=pivot_loc)
    pivot = bpy.context.active_object
    pivot.name = "ArmPivot"

    arm = box("ArmR", (0.14, 0.14, 0.55), (pivot_loc[0], pivot_loc[1], pivot_loc[2] - 0.27), uniform)
    arm.parent = pivot
    cap = cylinder("Cap", 0.2, 0.08, (pivot_loc[0], pivot_loc[1] + 0.3, pivot_loc[2] - 0.55),
                   cap_mat)
    cap.parent = pivot
    return pivot


def make_sign():
    sign_mat = make_material("Sign", (0.9, 0.9, 0.85), 0.5)
    box("Sign", (0.5, 0.02, 0.2), (-1.0, 1.88, 2.5), sign_mat)


def add_lights_and_camera():
    bpy.ops.object.light_add(type="SUN", location=(4, -4, 8))
    sun = bpy.context.active_object
    sun.name = "Sun"
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(-35))

    bpy.ops.object.light_add(type="AREA", location=(-4, 3, 4))
    fill = bpy.context.active_object
    fill.name = "Fill"
    fill.data.energy = 200.0
    fill.data.size = 5.0

    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.6, 0.75, 0.95, 1.0)
    bpy.context.scene.world = world

    bpy.ops.object.empty_add(location=(0, 0.8, 1.0))
    target = bpy.context.active_object
    target.name = "CameraTarget"

    bpy.ops.object.camera_add(location=(3.5, -4.0, 2.2))
    camera = bpy.context.active_object
    camera.name = "Camera"
    track = camera.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    bpy.context.scene.camera = camera
    return camera, sun


def animate(camera, sun, pivot, frames):
    """Frame plan (matches Plan.md section 5, scaled to the frame count)."""
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = frames

    start_pos = camera.location.copy()
    end_pos = (1.5, -2.5, 1.8)
    last = max(frames - 1, 1)

    for frame in range(1, frames + 1):
        t = (frame - 1) / last

        # Camera: dolly in for the first 40%, then a small orbit around the figure.
        if t < 0.4:
            k = t / 0.4
            pos = [start_pos[i] + (end_pos[i] - start_pos[i]) * k for i in range(3)]
        else:
            k = (t - 0.4) / 0.6
            angle = math.radians(-15 + 30 * k)
            radius = math.hypot(end_pos[0], end_pos[1])
            base_angle = math.atan2(end_pos[1], end_pos[0])
            pos = [radius * math.cos(base_angle + angle), radius * math.sin(base_angle + angle),
                   end_pos[2]]
        camera.location = pos
        camera.keyframe_insert(data_path="location", frame=frame)

        # Cap: raise between 40% and 65% of the timeline, lower it back by 90%.
        if t < 0.4:
            lift = 0.0
        elif t < 0.65:
            lift = (t - 0.4) / 0.25
        elif t < 0.9:
            lift = 1.0 - (t - 0.65) / 0.25
        else:
            lift = 0.0
        pivot.rotation_euler.x = math.radians(-70 * lift)
        pivot.keyframe_insert(data_path="rotation_euler", index=0, frame=frame)

        # Sun strengthens over time, like the sun coming up.
        sun.data.energy = 3.0 + 1.5 * t
        sun.data.keyframe_insert(data_path="energy", frame=frame)


def setup_render(res, out_dir):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = os.path.join(out_dir, "frame_")


def main():
    args = parse_args()
    out_dir = os.path.abspath(args.out)
    os.makedirs(out_dir, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    make_environment()
    make_sign()
    pivot = make_figure()
    camera, sun = add_lights_and_camera()
    animate(camera, sun, pivot, args.frames)
    setup_render(args.res, out_dir)

    bpy.ops.render.render(animation=True)
    print(f"Rendered {args.frames} frames to {out_dir}")


if __name__ == "__main__":
    main()
