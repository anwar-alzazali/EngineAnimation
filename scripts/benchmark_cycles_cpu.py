import argparse
import json
import os
import sys
import time

import bpy


def arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    values = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return parser.parse_args(values)


def main():
    args = arguments()
    output = os.path.abspath(args.output)
    os.makedirs(os.path.dirname(output), exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.render.resolution_x = 320
    scene.render.resolution_y = 568
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.render.filepath = output

    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, -1))
    floor = bpy.context.object
    floor.name = "Lantai_Uji"

    bpy.ops.mesh.primitive_monkey_add(location=(0, 0, 0))
    subject = bpy.context.object
    subject.name = "Subjek_Uji"

    material = bpy.data.materials.new(name="Material_Uji")
    material.diffuse_color = (0.18, 0.42, 0.72, 1.0)
    subject.data.materials.append(material)

    camera_data = bpy.data.cameras.new("Kamera_Uji")
    camera = bpy.data.objects.new("Kamera_Uji", camera_data)
    scene.collection.objects.link(camera)
    camera.location = (4.2, -6.5, 3.2)
    camera.rotation_euler = (1.15, 0.0, 0.58)
    camera_data.lens = 50
    scene.camera = camera

    light_data = bpy.data.lights.new(name="Lampu_Uji", type="AREA")
    light = bpy.data.objects.new(name="Lampu_Uji", object_data=light_data)
    scene.collection.objects.link(light)
    light.location = (1.5, -3.5, 5.0)
    light_data.energy = 450
    light_data.shape = "DISK"
    light_data.size = 4

    started = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    elapsed = time.perf_counter() - started

    if not os.path.isfile(output) or os.path.getsize(output) == 0:
        raise RuntimeError("Render tidak menghasilkan PNG yang valid.")

    report = {
        "blender_version": bpy.app.version_string,
        "render_engine": scene.render.engine,
        "device": scene.cycles.device,
        "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        "samples": scene.cycles.samples,
        "render_seconds": round(elapsed, 3),
        "output": output,
        "output_bytes": os.path.getsize(output),
    }
    report_path = os.path.splitext(output)[0] + ".json"
    with open(report_path, "w", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
    print("BENCHMARK_REPORT=" + json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
