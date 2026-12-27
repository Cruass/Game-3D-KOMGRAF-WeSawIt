import os
import math
import bpy


def bersihkan_scene():
    """Menghapus semua objek default (Cube, Light, Camera) di scene."""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()


def buat_material(nama, warna, metallic=0.0, roughness=0.5):
    """Membuat material sederhana dengan Principled BSDF."""
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = warna
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def terapkan_material(obj, mat):
    """Memasang material ke objek."""
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def buat_kunci_rs():
    """A-01: Kunci Ruangan RS (kepala torus, batang silinder, dan gigi kunci)."""
    bersihkan_scene()

    # Material logam kuningan tua untuk kunci
    mat_kunci = buat_material(
        "Mat_Kunci_Kuningan",
        warna=(0.78, 0.58, 0.20, 1.0),
        metallic=0.85,
        roughness=0.35,
    )

    daftar_bagian = []

    # 1. Kepala kunci berbentuk cincin (torus)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.035,
        minor_radius=0.008,
        major_segments=24,
        minor_segments=12,
        location=(-0.06, 0.0, 0.0),
    )
    kepala = bpy.context.active_object
    kepala.name = "Kepala_Kunci"
    terapkan_material(kepala, mat_kunci)
    daftar_bagian.append(kepala)

    # 2. Batang kunci berbentuk silinder memanjang di sumbu X
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=0.007,
        depth=0.14,
        location=(0.04, 0.0, 0.0),
        rotation=(0.0, math.radians(90), 0.0),
    )
    batang = bpy.context.active_object
    batang.name = "Batang_Kunci"
    terapkan_material(batang, mat_kunci)
    daftar_bagian.append(batang)

    # 3. Gigi kunci dari 3 balok kecil menggunakan loop
    posisi_gigi = [
        (0.065, 0.014, 0.018),  # (posisi_x, lebar_x, panjang_y)
        (0.085, 0.012, 0.012),
        (0.102, 0.014, 0.022),
    ]
    for i, (pos_x, lebar_x, panjang_y) in enumerate(posisi_gigi):
        bpy.ops.mesh.primitive_cube_add(
            size=1.0,
            location=(pos_x, -(panjang_y / 2.0) - 0.004, 0.0),
        )
        gigi = bpy.context.active_object
        gigi.name = f"Gigi_Kunci_{i + 1}"
        gigi.scale = (lebar_x, panjang_y, 0.008)
        terapkan_material(gigi, mat_kunci)
        daftar_bagian.append(gigi)

    # 4. Gabungkan semua bagian menjadi satu mesh
    bpy.ops.object.select_all(action='DESELECT')
    for obj in daftar_bagian:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = daftar_bagian[0]
    bpy.ops.object.join()

    kunci = bpy.context.active_object
    kunci.name = "Kunci_RS"
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    return kunci


def ekspor_glb(nama_file):
    """Menyimpan hasil model 3D ke format .glb di folder yang sama dengan skrip."""
    if "__file__" in globals():
        folder = os.path.dirname(os.path.abspath(__file__))
    else:
        folder = bpy.path.abspath("//") or os.getcwd()

    path_output = os.path.join(folder, nama_file)
    bpy.ops.export_scene.gltf(filepath=path_output, export_format='GLB')
    print(f"Berhasil ekspor: {path_output}")


if __name__ == "__main__":
    buat_kunci_rs()
    ekspor_glb("kunci_rs.glb")
