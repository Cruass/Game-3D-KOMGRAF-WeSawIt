import os
import math
import bpy

# ==========================================================
# B-04 · KOTAK P3K DINDING
# Boks balok putih dengan ornamen tanda palang merah dari dua
# balok bersilang di bagian depan.
# Origin: (0, 0, 0) tepat di sisi belakang tengah (nempel rata ke dinding)
# Menghadap depan = arah -Y (di Godot = +Z)
# ==========================================================

def bersihkan_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)


def buat_material(nama, warna, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = warna
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def buat_balok(nama, x1, x2, y1, y2, z1, z2, mat, target_list):
    cx, cy, cz = (x1 + x2) / 2.0, (y1 + y2) / 2.0, (z1 + z2) / 2.0
    sx, sy, sz = abs(x2 - x1), abs(y2 - y1), abs(z2 - z1)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    target_list.append(obj)
    return obj


def gabung_objek(daftar_objek, nama_akhir):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in daftar_objek:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = daftar_objek[0]
    bpy.ops.object.join()
    hasil = bpy.context.active_object
    hasil.name = nama_akhir
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    return hasil


def buat_kotak_p3k():
    bersihkan_scene()

    mat_putih  = buat_material("Mat_P3K_Putih",  (0.86, 0.87, 0.84, 1.0), metallic=0.10, roughness=0.45)
    mat_merah  = buat_material("Mat_P3K_Merah",  (0.68, 0.06, 0.06, 1.0), metallic=0.05, roughness=0.40)
    mat_logam  = buat_material("Mat_P3K_Logam",  (0.55, 0.57, 0.58, 1.0), metallic=0.85, roughness=0.32)

    bagian = []

    # Dimensi kotak P3K dinding (satuan meter)
    lebar  = 0.36  # sumbu X
    tebal  = 0.14  # sumbu Y (menjorok ke -Y dari dinding Y = 0)
    tinggi = 0.42  # sumbu Z
    hx = lebar / 2.0
    hz = tinggi / 2.0

    # 1. Badan boks balok putih utama
    buat_balok("Boks_Utama", -hx, hx, -tebal, 0.0, -hz, hz, mat_putih, bagian)

    # 2. Panel pintu depan sedikit menonjol (memberi efek garis celah pintu)
    tebal_pintu = 0.016
    y_pintu = -tebal - tebal_pintu
    buat_balok("Pintu_Depan", -hx + 0.008, hx - 0.008, y_pintu, -tebal, -hz + 0.008, hz - 0.008, mat_putih, bagian)

    # 3. Ornamen tanda palang merah (+) dari dua balok bersilang di bagian depan
    tebal_palang   = 0.010
    panjang_palang = 0.18
    lebar_palang   = 0.052
    y_palang       = y_pintu - tebal_palang

    buat_balok(
        "Palang_Vertikal",
        -lebar_palang / 2.0, lebar_palang / 2.0,
        y_palang, y_pintu,
        -panjang_palang / 2.0, panjang_palang / 2.0,
        mat_merah, bagian
    )
    buat_balok(
        "Palang_Horizontal",
        -panjang_palang / 2.0, panjang_palang / 2.0,
        y_palang, y_pintu,
        -lebar_palang / 2.0, lebar_palang / 2.0,
        mat_merah, bagian
    )

    # 4. Dua engsel logam di sisi kiri & pegangan kait kecil di sisi kanan
    for i, z_engsel in enumerate([-0.12, 0.12], start=1):
        buat_balok(f"Engsel_{i}", -hx - 0.008, -hx + 0.004, -tebal - 0.010, -tebal + 0.012, z_engsel - 0.020, z_engsel + 0.020, mat_logam, bagian)

    buat_balok("Pegangan_Kunci", hx - 0.032, hx - 0.018, y_pintu - 0.016, y_pintu, -0.042, 0.042, mat_logam, bagian)

    gabung_objek(bagian, "Kotak_P3K-col")


def ekspor_glb(nama_file):
    folder = os.path.dirname(os.path.abspath(__file__))
    path_output = os.path.join(folder, nama_file)
    os.makedirs(folder, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=path_output,
        export_format='GLB',
        export_yup=True,
    )
    print("B-04 Kotak P3K Dinding berhasil diekspor ke:", path_output)


if __name__ == "__main__":
    buat_kotak_p3k()
    ekspor_glb("kotak_p3k_dinding.glb")

