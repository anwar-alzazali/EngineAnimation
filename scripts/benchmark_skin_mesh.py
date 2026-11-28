"""Eksperimen mesh karakter kontinu dengan Skin Modifier dan bobot armature."""

import argparse
import json
import math
import os
import sys
import time
import importlib.util

import bpy
from mathutils import Vector

SPEC = importlib.util.spec_from_file_location(
    "benchmark_character_rig", os.path.join(os.path.dirname(__file__), "benchmark_character_rig.py")
)
BASE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BASE)


def argumen():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    nilai = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return parser.parse_args(nilai)


# Pusat graf berada di panggul, bukan di antara kedua kaki. Dengan demikian,
# tidak ada ruas vertikal dari panggul ke lantai yang terbaca sebagai kaki ketiga.
# Titik pusat dan sambungan membentuk satu graf tubuh; radius adalah setengah lebar
# penampang pada sumbu lokal X/Y. Semua koordinat mengikuti ruang lokal armature.
TITIK = [
    ("pusat_panggul", (0.0, 0.0, 0.92), 0.19),
    ("pinggang", (0.0, 0.0, 1.04), 0.17),
    ("dada", (0.0, 0.0, 1.38), 0.25),
    ("bahu_tengah", (0.0, 0.0, 1.58), 0.19),
    ("leher", (0.0, 0.0, 1.82), 0.085),
    ("kepala_bawah", (0.0, 0.0, 1.98), 0.14),
    ("kepala_atas", (0.0, 0.0, 2.22), 0.16),
    ("bahu_kiri", (-0.22, 0.0, 1.56), 0.12),
    ("siku_kiri", (-0.49, 0.0, 1.28), 0.085),
    ("pergelangan_kiri", (-0.57, 0.0, 0.96), 0.065),
    ("bahu_kanan", (0.22, 0.0, 1.56), 0.12),
    ("siku_kanan", (0.49, 0.0, 1.28), 0.085),
    ("pergelangan_kanan", (0.57, 0.0, 0.96), 0.065),
    ("pinggul_kiri", (-0.12, 0.0, 0.91), 0.13),
    ("lutut_kiri", (-0.17, 0.0, 0.51), 0.09),
    ("pergelangan_kaki_kiri", (-0.19, 0.0, 0.10), 0.065),
    ("pinggul_kanan", (0.12, 0.0, 0.91), 0.13),
    ("lutut_kanan", (0.17, 0.0, 0.51), 0.09),
    ("pergelangan_kaki_kanan", (0.19, 0.0, 0.10), 0.065),
    # Telapak sederhana berbentuk mitten; jari individual belum dimodelkan.
    ("telapak_kiri", (-0.61, -0.015, 0.82), 0.075),
    ("ibu_jari_kiri", (-0.72, -0.025, 0.86), 0.045),
    ("ujung_jari_kiri", (-0.62, -0.025, 0.68), 0.05),
    ("telapak_kanan", (0.61, -0.015, 0.82), 0.075),
    ("ibu_jari_kanan", (0.72, -0.025, 0.86), 0.045),
    ("ujung_jari_kanan", (0.62, -0.025, 0.68), 0.05),
    # Kaki memiliki tumit dan ujung depan agar tidak berakhir sebagai tabung.
    ("punggung_kaki_kiri", (-0.19, -0.10, 0.065), 0.075),
    ("tumit_kiri", (-0.19, 0.075, 0.065), 0.055),
    ("ujung_kaki_kiri", (-0.19, -0.27, 0.045), 0.045),
    ("punggung_kaki_kanan", (0.19, -0.10, 0.065), 0.075),
    ("tumit_kanan", (0.19, 0.075, 0.065), 0.055),
    ("ujung_kaki_kanan", (0.19, -0.27, 0.045), 0.045),
]
SAMBUNGAN = [
    (0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6),
    (3, 7), (7, 8), (8, 9),
    (3, 10), (10, 11), (11, 12),
    (0, 13), (13, 14), (14, 15),
    (0, 16), (16, 17), (17, 18),
    (9, 19), (19, 20), (19, 21),
    (12, 22), (22, 23), (22, 24),
    (15, 25), (25, 26), (25, 27),
    (18, 28), (28, 29), (28, 30),
]

# Setiap ruas diberi kelompok tulang terdekat. Pada titik sambungan, pembobotan
# dibagi ke tulang-tulang yang bertemu agar tidak menjadi engsel yang kaku.
PEMETAAN = {
    (0, 1): "akar", (1, 2): "tulang_belakang", (2, 3): "tulang_belakang",
    (3, 4): "tulang_belakang", (4, 5): "leher_kepala", (5, 6): "leher_kepala",
    (3, 7): "lengan_atas_kiri", (7, 8): "lengan_atas_kiri",
    (8, 9): "lengan_bawah_kiri",
    (3, 10): "lengan_atas_kanan", (10, 11): "lengan_atas_kanan",
    (11, 12): "lengan_bawah_kanan",
    (0, 13): "paha_kiri", (13, 14): "paha_kiri", (14, 15): "betis_kiri",
    (0, 16): "paha_kanan", (16, 17): "paha_kanan", (17, 18): "betis_kanan",
    (9, 19): "lengan_bawah_kiri", (19, 20): "lengan_bawah_kiri", (19, 21): "lengan_bawah_kiri",
    (12, 22): "lengan_bawah_kanan", (22, 23): "lengan_bawah_kanan", (22, 24): "lengan_bawah_kanan",
    (15, 25): "betis_kiri", (25, 26): "betis_kiri", (25, 27): "betis_kiri",
    (18, 28): "betis_kanan", (28, 29): "betis_kanan", (28, 30): "betis_kanan",
}


def buat_mesh_kontinu(rig):
    vertices = [p for _, p, _ in TITIK]
    edges = SAMBUNGAN
    mesh = bpy.data.meshes.new("Mesh_Kontinu_Karakter")
    mesh.from_pydata(vertices, edges, [])
    mesh.update()
    tubuh = bpy.data.objects.new("Tubuh_Mesh_Kontinu", mesh)
    bpy.context.collection.objects.link(tubuh)

    skin = tubuh.modifiers.new("Permukaan_Kontinu", "SKIN")
    for indeks, (_, _, radius) in enumerate(TITIK):
        skin_data = mesh.skin_vertices[0].data[indeks]
        skin_data.radius = (radius, radius * 0.78)
    mesh.skin_vertices[0].data[0].use_root = True

    # Skin menghasilkan permukaan tunggal dari graf; subdivision menghaluskan
    # kontur sebelum deformasi armature.
    halus = tubuh.modifiers.new("Subdivisi_Permukaan", "SUBSURF")
    halus.levels = 2
    halus.render_levels = 2

    grup = {nama: tubuh.vertex_groups.new(name=nama) for nama in rig.data.bones.keys()}
    insiden = {i: [] for i in range(len(TITIK))}
    for a, b in edges:
        nama_tulang = PEMETAAN[(a, b)]
        insiden[a].append(nama_tulang)
        insiden[b].append(nama_tulang)
    for indeks, daftar_tulang in insiden.items():
        tulang = list(dict.fromkeys(daftar_tulang))
        if not tulang:
            tulang = ["akar"]
        bobot = 1.0 / len(tulang)
        for nama in tulang:
            if nama in grup:
                grup[nama].add([indeks], bobot, "REPLACE")

    arm = tubuh.modifiers.new("Deformasi_Armature", "ARMATURE")
    arm.object = rig
    tubuh.parent = rig

    material = bpy.data.materials.new("Material_Mesh_Kontinu")
    material.diffuse_color = (0.22, 0.39, 0.62, 1.0)
    tubuh.data.materials.append(material)
    return tubuh


def animasi(rig):
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, 24
    gerak = [
        (1, -0.55, 0.55),
        (7, 0.0, 0.0),
        (13, 0.55, -0.55),
        (19, 0.0, 0.0),
        (24, -0.55, 0.55),
    ]
    for frame, kiri, kanan in gerak:
        scene.frame_set(frame)
        for nama, sudut in (
            ("lengan_atas_kiri", -0.65 if frame in (1, 13, 24) else 0.65),
            ("lengan_atas_kanan", 0.65 if frame in (1, 13, 24) else -0.65),
            ("lengan_bawah_kiri", 0.10 if kiri > 0 else -0.05),
            ("lengan_bawah_kanan", 0.10 if kanan > 0 else -0.05),
            ("paha_kiri", kiri), ("paha_kanan", kanan),
            ("betis_kiri", max(0.0, kiri) * 0.8),
            ("betis_kanan", max(0.0, kanan) * 0.8),
        ):
            bone = rig.pose.bones[nama]
            bone.rotation_mode = "XYZ"
            bone.rotation_euler[0] = sudut
            bone.keyframe_insert(data_path="rotation_euler", frame=frame, group="Siklus_Gerak")


def main():
    args = argumen()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = BASE.setup_scene(args.output_dir)
    rig = BASE.build_rig()
    buat_mesh_kontinu(rig)
    animasi(rig)
    os.makedirs(args.output_dir, exist_ok=True)
    mulai = time.perf_counter()
    daftar = []
    # Pastikan pose memang berubah sebelum frame diserahkan ke renderer.
    # Sumbu X lokal dipakai untuk menekuk anggota gerak, bukan memuntirnya.
    pose_terukur = {}
    for frame in (1, 7, 13, 19, 24):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        pose_terukur[frame] = {
            nama: tuple(round(float(v), 5) for v in rig.pose.bones[nama].matrix_basis.to_euler())
            for nama in ("lengan_atas_kiri", "lengan_atas_kanan", "paha_kiri", "paha_kanan")
        }
        nama = f"mesh_kontinu_{frame:04d}.png"
        path = os.path.join(args.output_dir, nama)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        if not os.path.isfile(path) or os.path.getsize(path) == 0:
            raise RuntimeError(f"Frame {frame} gagal dibuat.")
        daftar.append({"frame": frame, "file": nama, "bytes": os.path.getsize(path)})
    laporan = {
        "blender_version": bpy.app.version_string,
        "render_engine": scene.render.engine,
        "device": scene.cycles.device,
        "fps": scene.render.fps,
        "frame_count": len(daftar),
        "bone_count": len(rig.data.bones),
        "source_vertex_count": len(TITIK),\n        "extremitas": "telapak_mitten_dan_kaki_dengan_tumit_ujung",
        "source_edge_count": len(SAMBUNGAN),
        "surface_method": "Skin Modifier + Subdivision + Armature",
        "pose_test": "tekukan_sumbu_x_lokal_lengan_0.65_rad_dan_paha_0.55_rad",
        "pose_per_frame": pose_terukur,
        "frames": daftar,
        "elapsed_seconds": round(time.perf_counter() - mulai, 3),
        "status_kualitas": "eksperimen; perlu inspeksi visual dan uji deformasi",
    }
    with open(os.path.join(args.output_dir, "mesh-report.json"), "w", encoding="utf-8") as file:
        json.dump(laporan, file, ensure_ascii=False, indent=2)
    print("MESH_CONTINUITY_REPORT=" + json.dumps(laporan, ensure_ascii=False))


if __name__ == "__main__":
    main()
