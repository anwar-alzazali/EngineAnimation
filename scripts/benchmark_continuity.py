"""Uji kontinuitas siluet, sendi, dan siklus gerak karakter."""

import argparse
import importlib.util
import json
import os
import sys
import time

import bpy
from mathutils import Vector

SPEC = importlib.util.spec_from_file_location(
    "benchmark_character_rig", os.path.join(os.path.dirname(__file__), "benchmark_character_rig.py")
)
BASE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BASE)


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return parser.parse_args(args)


def tambah_bagian(rig, nama, tulang, lokasi, skala, warna=(0.24, 0.48, 0.72, 1.0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=lokasi)
    bagian = bpy.context.object
    bagian.name = nama
    bagian.scale = skala
    bpy.ops.object.shade_smooth()
    material = bpy.data.materials.new("Mat_" + nama)
    material.diffuse_color = warna
    bagian.data.materials.append(material)
    bagian.parent = rig
    bagian.parent_type = "BONE"
    bagian.parent_bone = tulang
    bagian.matrix_world.translation = Vector(lokasi)
    return bagian


def bangun_siluet(rig):
    # Volume badan dan kepala menutup celah siluet mannequin awal.
    tambah_bagian(rig, "Badan_Atas", "tulang_belakang", (0, 0, 1.37), (0.25, 0.15, 0.37))
    tambah_bagian(rig, "Kepala", "leher_kepala", (0, 0, 2.12), (0.19, 0.17, 0.24))
    # Bola sendi memperhalus sambungan ruas; setiap bagian mengikuti tulang terkait.
    sendi = [
        ("Bahu_Kiri", "lengan_atas_kiri", (-0.15, 0, 1.57), (0.105, 0.105, 0.105)),
        ("Siku_Kiri", "lengan_bawah_kiri", (-0.48, 0, 1.28), (0.085, 0.085, 0.085)),
        ("Bahu_Kanan", "lengan_atas_kanan", (0.15, 0, 1.57), (0.105, 0.105, 0.105)),
        ("Siku_Kanan", "lengan_bawah_kanan", (0.48, 0, 1.28), (0.085, 0.085, 0.085)),
        ("Pinggul_Kiri", "paha_kiri", (-0.10, 0, 0.94), (0.11, 0.11, 0.12)),
        ("Lutut_Kiri", "betis_kiri", (-0.16, 0, 0.52), (0.085, 0.085, 0.09)),
        ("Pinggul_Kanan", "paha_kanan", (0.10, 0, 0.94), (0.11, 0.11, 0.12)),
        ("Lutut_Kanan", "betis_kanan", (0.16, 0, 0.52), (0.085, 0.085, 0.09)),
    ]
    for nama, tulang, lokasi, skala in sendi:
        tambah_bagian(rig, nama, tulang, lokasi, skala)


def animasikan_siklus(rig):
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, 24
    kunci = [
        (1, -0.28, 0.28),
        (7, 0.00, 0.00),
        (13, 0.28, -0.28),
        (19, 0.00, 0.00),
        (24, -0.28, 0.28),
    ]
    for frame, ayun_kiri, ayun_kanan in kunci:
        scene.frame_set(frame)
        for nama, sudut in (
            ("lengan_atas_kiri", -0.30 if frame in (1, 13, 24) else 0.30),
            ("lengan_atas_kanan", 0.30 if frame in (1, 13, 24) else -0.30),
            ("paha_kiri", ayun_kiri),
            ("paha_kanan", ayun_kanan),
            ("betis_kiri", max(0.0, ayun_kiri) * 0.8),
            ("betis_kanan", max(0.0, ayun_kanan) * 0.8),
        ):
            tulang = rig.pose.bones[nama]
            tulang.rotation_mode = "XYZ"
            tulang.rotation_euler[1] = sudut
            tulang.keyframe_insert(data_path="rotation_euler", frame=frame, group="Gerak")
    if rig.animation_data and rig.animation_data.action:
        for fcurve in rig.animation_data.action.fcurves:
            for key in fcurve.keyframe_points:
                key.interpolation = "BEZIER"


def main():
    args = parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = BASE.setup_scene(args.output_dir)
    rig = BASE.build_rig()
    BASE.build_weighted_body(rig)
    bangun_siluet(rig)
    animasikan_siklus(rig)

    mulai = time.perf_counter()
    hasil = []
    for frame in (1, 7, 13, 19, 24):
        scene.frame_set(frame)
        keluaran = os.path.join(args.output_dir, f"kontinuitas_{frame:04d}.png")
        scene.render.filepath = keluaran
        bpy.ops.render.render(write_still=True)
        if not os.path.isfile(keluaran) or os.path.getsize(keluaran) == 0:
            raise RuntimeError(f"Frame {frame} gagal dirender.")
        hasil.append({"frame": frame, "file": keluaran, "bytes": os.path.getsize(keluaran)})

    laporan = {
        "blender_version": bpy.app.version_string,
        "render_engine": scene.render.engine,
        "device": scene.cycles.device,
        "fps": scene.render.fps,
        "bone_count": len(rig.data.bones),
        "frame_count": len(hasil),
        "frames": hasil,
        "elapsed_seconds": round(time.perf_counter() - mulai, 3),
        "catatan": "Bukti siluet dan gerak prototipe; belum menyatakan anatomi atau kualitas produksi lulus.",
    }
    with open(os.path.join(args.output_dir, "continuity-report.json"), "w", encoding="utf-8") as file:
        json.dump(laporan, file, ensure_ascii=False, indent=2)
    print("CONTINUITY_REPORT=" + json.dumps(laporan, ensure_ascii=False))


if __name__ == "__main__":
    main()
