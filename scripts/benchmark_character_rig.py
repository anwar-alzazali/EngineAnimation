"""Render karakter mannequin dengan armature dan keyframe melalui Blender."""

import argparse
import json
import math
import os
import sys
import time

import bpy
from mathutils import Vector, Quaternion


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return parser.parse_args(args)


def make_bone(name, head, tail, parent=None):
    bone = armature_data.edit_bones.new(name)
    bone.head = head
    bone.tail = tail
    if parent:
        bone.parent = armature_data.edit_bones[parent]
        bone.use_connect = False


def cylinder_vertices(a, b, radius=0.075, sides=10):
    start, end = Vector(a), Vector(b)
    axis = (end - start).normalized()
    helper = Vector((0, 1, 0))
    if abs(axis.dot(helper)) > 0.95:
        helper = Vector((1, 0, 0))
    u = axis.cross(helper).normalized()
    v = axis.cross(u).normalized()
    vertices = []
    for point in (start, end):
        for index in range(sides):
            angle = 2.0 * math.pi * index / sides
            p = point + radius * (math.cos(angle) * u + math.sin(angle) * v)
            vertices.append(tuple(p))
    faces = []
    for index in range(sides):
        nxt = (index + 1) % sides
        faces.append((index, nxt, sides + nxt, sides + index))
    faces.append(tuple(range(sides - 1, -1, -1)))
    faces.append(tuple(range(sides, 2 * sides)))
    return vertices, faces


def build_rig():
    global armature_data
    armature_data = bpy.data.armatures.new("Rangka_Manusia")
    rig = bpy.data.objects.new("Karakter_Rig", armature_data)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")

    make_bone("akar", (0, 0, 0.9), (0, 0, 1.0))
    make_bone("tulang_belakang", (0, 0, 1.0), (0, 0, 1.65), "akar")
    make_bone("leher_kepala", (0, 0, 1.65), (0, 0, 2.05), "tulang_belakang")
    make_bone("lengan_atas_kiri", (-0.12, 0, 1.58), (-0.48, 0, 1.28), "tulang_belakang")
    make_bone("lengan_bawah_kiri", (-0.48, 0, 1.28), (-0.55, 0, 0.92), "lengan_atas_kiri")
    make_bone("lengan_atas_kanan", (0.12, 0, 1.58), (0.48, 0, 1.28), "tulang_belakang")
    make_bone("lengan_bawah_kanan", (0.48, 0, 1.28), (0.55, 0, 0.92), "lengan_atas_kanan")
    make_bone("paha_kiri", (-0.10, 0, 0.95), (-0.16, 0, 0.52), "akar")
    make_bone("betis_kiri", (-0.16, 0, 0.52), (-0.18, 0, 0.08), "paha_kiri")
    make_bone("paha_kanan", (0.10, 0, 0.95), (0.16, 0, 0.52), "akar")
    make_bone("betis_kanan", (0.16, 0, 0.52), (0.18, 0, 0.08), "paha_kanan")
    bpy.ops.object.mode_set(mode="OBJECT")
    rig.show_in_front = True
    return rig


def build_weighted_body(rig):
    vertices, faces, assignments = [], [], []
    bone_segments = {
        "tulang_belakang": ((0, 0, 1.0), (0, 0, 1.65), 0.14),
        "leher_kepala": ((0, 0, 1.65), (0, 0, 2.05), 0.13),
        "lengan_atas_kiri": ((-0.12, 0, 1.58), (-0.48, 0, 1.28), 0.075),
        "lengan_bawah_kiri": ((-0.48, 0, 1.28), (-0.55, 0, 0.92), 0.065),
        "lengan_atas_kanan": ((0.12, 0, 1.58), (0.48, 0, 1.28), 0.075),
        "lengan_bawah_kanan": ((0.48, 0, 1.28), (0.55, 0, 0.92), 0.065),
        "paha_kiri": ((-0.10, 0, 0.95), (-0.16, 0, 0.52), 0.09),
        "betis_kiri": ((-0.16, 0, 0.52), (-0.18, 0, 0.08), 0.065),
        "paha_kanan": ((0.10, 0, 0.95), (0.16, 0, 0.52), 0.09),
        "betis_kanan": ((0.16, 0, 0.52), (0.18, 0, 0.08), 0.065),
    }
    for bone_name, (head, tail, radius) in bone_segments.items():
        part_vertices, part_faces = cylinder_vertices(head, tail, radius)
        offset = len(vertices)
        vertices.extend(part_vertices)
        faces.extend(tuple(offset + index for index in face) for face in part_faces)
        assignments.extend([bone_name] * len(part_vertices))

    mesh = bpy.data.meshes.new("Geometri_Karakter")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    body = bpy.data.objects.new("Tubuh_Karakter", mesh)
    bpy.context.collection.objects.link(body)

    for bone_name in bone_segments:
        body.vertex_groups.new(name=bone_name)
    for index, bone_name in enumerate(assignments):
        body.vertex_groups[bone_name].add([index], 1.0, "REPLACE")

    modifier = body.modifiers.new("Deformasi_Rangka", "ARMATURE")
    modifier.object = rig
    body.parent = rig

    material = bpy.data.materials.new("Material_Karakter")
    material.diffuse_color = (0.18, 0.42, 0.72, 1.0)
    body.data.materials.append(material)
    return body


def animate(rig):
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, 24
    for frame, swing in ((1, -0.35), (12, 0.45), (24, -0.35)):
        scene.frame_set(frame)
        left = rig.pose.bones["lengan_atas_kiri"]
        right = rig.pose.bones["lengan_atas_kanan"]
        left.rotation_mode = "XYZ"
        right.rotation_mode = "XYZ"
        left.rotation_euler[1] = swing
        right.rotation_euler[1] = -swing
        left.keyframe_insert(data_path="rotation_euler", frame=frame, group="Lengan")
        right.keyframe_insert(data_path="rotation_euler", frame=frame, group="Lengan")
        spine = rig.pose.bones["tulang_belakang"]
        spine.rotation_mode = "XYZ"
        spine.rotation_euler[1] = 0.04 if frame == 12 else 0.0
        spine.keyframe_insert(data_path="rotation_euler", frame=frame, group="Badan")


def setup_scene(output_dir):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.render.resolution_x = 320
    scene.render.resolution_y = 568
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    if scene.world is None:
        scene.world = bpy.data.worlds.new("Dunia_Render")
    scene.world.color = (0.08, 0.08, 0.08)

    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, -0.03))
    bpy.ops.object.camera_add(location=(3.8, -7.0, 2.5))
    camera = bpy.context.object
    camera.rotation_euler = (Vector((0, 0, 1.0)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 3.1
    scene.camera = camera

    bpy.ops.object.light_add(type="AREA", location=(1.5, -4.0, 4.0))
    light = bpy.context.object
    light.data.energy = 500
    light.data.shape = "DISK"
    light.data.size = 4

    os.makedirs(output_dir, exist_ok=True)
    return scene


def main():
    args = parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = setup_scene(args.output_dir)
    rig = build_rig()
    build_weighted_body(rig)
    animate(rig)

    started = time.perf_counter()
    frames = []
    for frame in (1, 12, 24):
        scene.frame_set(frame)
        output = os.path.join(args.output_dir, f"karakter_{frame:04d}.png")
        scene.render.filepath = output
        bpy.ops.render.render(write_still=True)
        if not os.path.isfile(output) or os.path.getsize(output) == 0:
            raise RuntimeError(f"Frame {frame} gagal dirender.")
        frames.append({"frame": frame, "file": output, "bytes": os.path.getsize(output)})
    report = {
        "blender_version": bpy.app.version_string,
        "render_engine": scene.render.engine,
        "device": scene.cycles.device,
        "fps": scene.render.fps,
        "frames": frames,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "bone_count": len(rig.data.bones),
        "animated_bones": ["lengan_atas_kiri", "lengan_atas_kanan", "tulang_belakang"],
    }
    with open(os.path.join(args.output_dir, "rig-report.json"), "w", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
    print("RIG_BENCHMARK=" + json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
