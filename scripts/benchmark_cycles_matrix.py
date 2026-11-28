"""Benchmark matriks resolusi Blender Cycles CPU tanpa GPU dedicated."""

import json
import os
import resource
import sys
import time

import bpy


RESOLUTIONS = ((320, 568), (540, 960), (1080, 1920))


def parse_args():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    values = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return parser.parse_args(values)


def buat_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False

    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, -1))
    bpy.ops.mesh.primitive_monkey_add(location=(0, 0, 0))
    subjek = bpy.context.object
    material = bpy.data.materials.new(name="Material_Benchmark")
    material.diffuse_color = (0.18, 0.42, 0.72, 1.0)
    subjek.data.materials.append(material)

    kamera_data = bpy.data.cameras.new("Kamera_Benchmark")
    kamera = bpy.data.objects.new("Kamera_Benchmark", kamera_data)
    scene.collection.objects.link(kamera)
    kamera.location = (4.2, -6.5, 3.2)
    kamera.rotation_euler = (1.15, 0.0, 0.58)
    kamera_data.lens = 50
    scene.camera = kamera

    lampu_data = bpy.data.lights.new(name="Lampu_Benchmark", type="AREA")
    lampu = bpy.data.objects.new("Lampu_Benchmark", lampu_data)
    scene.collection.objects.link(lampu)
    lampu.location = (1.5, -3.5, 5.0)
    lampu_data.energy = 450
    lampu_data.shape = "DISK"
    lampu_data.size = 4
    return scene


def main():
    args = parse_args()
    output_dir = os.path.abspath(args.output_dir)
    os.makedirs(output_dir, exist_ok=True)
    scene = buat_scene()
    hasil = []

    for width, height in RESOLUTIONS:
        scene.render.resolution_x = width
        scene.render.resolution_y = height
        nama = f"cycles_{width}x{height}.png"
        tujuan = os.path.join(output_dir, nama)
        scene.render.filepath = tujuan

        mulai = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        durasi = time.perf_counter() - mulai

        if not os.path.isfile(tujuan) or os.path.getsize(tujuan) == 0:
            raise RuntimeError(f"Render {width}x{height} tidak menghasilkan PNG.")

        hasil.append({
            "resolution": [width, height],
            "samples": scene.cycles.samples,
            "render_seconds": round(durasi, 3),
            "output": nama,
            "output_bytes": os.path.getsize(tujuan),
        })

    laporan = {
        "blender_version": bpy.app.version_string,
        "render_engine": scene.render.engine,
        "device": scene.cycles.device,
        "fps": scene.render.fps,
        "results": hasil,
        "process_peak_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 2),
    }
    with open(os.path.join(output_dir, "benchmark-report.json"), "w", encoding="utf-8") as berkas:
        json.dump(laporan, berkas, ensure_ascii=False, indent=2)
    print("BENCHMARK_MATRIX=" + json.dumps(laporan, ensure_ascii=False))


if __name__ == "__main__":
    main()
