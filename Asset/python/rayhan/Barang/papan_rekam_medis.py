import os
import math
import bpy

# ==========================================================
# B-05 · PAPAN REKAM MEDIS
# Bingkai papan pengumuman dinding dengan beberapa lembaran
# kertas tipis bertumpuk + pin pengikat.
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


def buat_kertas(nama, lokasi, ukuran, rot_y_deg, mat, target_list):
    """Membuat lembaran kertas tipis sedikit miring pada bidang dinding (rotasi sumbu Y)."""
    bpy.ops.mesh.primitive_cube_add(
        size=1.0,
        location=lokasi,
        rotation=(0.0, math.radians(rot_y_deg), 0.0),
    )
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = ukuran
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    obj.data.materials.append(mat)
    target_list.append(obj)
    return obj


def buat_pin(nama, x, y_depan, z, mat, target_list):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=12,
        radius=0.008,
        depth=0.010,
        location=(x, y_depan - 0.005, z),
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    obj = bpy.context.active_object
    obj.name = nama
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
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


def buat_papan_rekam_medis():
    bersihkan_scene()

    # Material bingkai kayu tua, papan gabus (corkboard), beberapa variasi kertas, dan pin
    mat_bingkai   = buat_material("Mat_Papan_Bingkai",   (0.24, 0.16, 0.10, 1.0), metallic=0.05, roughness=0.68)
    mat_gabus     = buat_material("Mat_Papan_Gabus",     (0.45, 0.34, 0.22, 1.0), metallic=0.00, roughness=0.92)
    mat_kertas_1  = buat_material("Mat_Kertas_Putih",    (0.86, 0.85, 0.80, 1.0), metallic=0.00, roughness=0.82)
    mat_kertas_2  = buat_material("Mat_Kertas_Krem",     (0.82, 0.77, 0.64, 1.0), metallic=0.00, roughness=0.85)
    mat_kertas_3  = buat_material("Mat_Kertas_BiruRS",   (0.70, 0.78, 0.82, 1.0), metallic=0.00, roughness=0.80)
    mat_kertas_4  = buat_material("Mat_Kertas_Kuning",   (0.86, 0.80, 0.48, 1.0), metallic=0.00, roughness=0.80)
    mat_pin_merah = buat_material("Mat_Pin_Merah",       (0.72, 0.10, 0.10, 1.0), metallic=0.10, roughness=0.35)
    mat_pin_biru  = buat_material("Mat_Pin_Biru",        (0.14, 0.32, 0.65, 1.0), metallic=0.10, roughness=0.35)

    bagian = []

    # Dimensi papan pengumuman rekam medis (satuan meter)
    lebar   = 1.24   # sumbu X
    tinggi  = 0.86   # sumbu Z
    tebal_p = 0.022  # ketebalan papan dasar
    tebal_b = 0.040  # ketebalan bingkai luar
    lebar_b = 0.045  # lebar batang bingkai
    hx = lebar / 2.0
    hz = tinggi / 2.0

    # 1. Papan gabus dasar (nempel ke dinding Y = 0)
    buat_balok("Papan_Gabus", -hx + lebar_b, hx - lebar_b, -tebal_p, 0.0, -hz + lebar_b, hz - lebar_b, mat_gabus, bagian)

    # 2. Bingkai 4 sisi mengelilingi papan
    buat_balok("Bingkai_Atas",  -hx, hx, -tebal_b, 0.0,  hz - lebar_b, hz, mat_bingkai, bagian)
    buat_balok("Bingkai_Bawah", -hx, hx, -tebal_b, 0.0, -hz, -hz + lebar_b, mat_bingkai, bagian)
    buat_balok("Bingkai_Kiri",  -hx, -hx + lebar_b, -tebal_b, 0.0, -hz + lebar_b, hz - lebar_b, mat_bingkai, bagian)
    buat_balok("Bingkai_Kanan",  hx - lebar_b, hx,  -tebal_b, 0.0, -hz + lebar_b, hz - lebar_b, mat_bingkai, bagian)

    # 3. Beberapa lembaran kertas tipis bertumpuk (lapisan kedalaman -Y berbeda agar bebas Z-fighting)
    # Format: (x, z, lebar, tinggi, offset_lapisan, sudut_miring_deg, mat_kertas, mat_pin)
    daftar_kertas = [
        (-0.38,  0.14, 0.22, 0.29, 0.002,  -2.5, mat_kertas_1, mat_pin_merah),
        (-0.34,  0.10, 0.21, 0.27, 0.006,   3.5, mat_kertas_2, mat_pin_biru),
        (-0.08,  0.16, 0.24, 0.30, 0.002,   1.8, mat_kertas_3, mat_pin_merah),
        ( 0.00,  0.11, 0.20, 0.25, 0.006,  -4.0, mat_kertas_1, mat_pin_merah),
        ( 0.34,  0.15, 0.25, 0.28, 0.002,   2.0, mat_kertas_1, mat_pin_biru),
        ( 0.40,  0.08, 0.16, 0.18, 0.006,  -5.5, mat_kertas_4, mat_pin_merah),
        (-0.30, -0.18, 0.26, 0.22, 0.003,   3.0, mat_kertas_2, mat_pin_biru),
        (-0.18, -0.20, 0.19, 0.24, 0.007,  -3.2, mat_kertas_1, mat_pin_merah),
        ( 0.12, -0.17, 0.23, 0.27, 0.003,  -1.5, mat_kertas_3, mat_pin_biru),
        ( 0.20, -0.22, 0.14, 0.14, 0.008,   6.0, mat_kertas_4, mat_pin_merah),
        ( 0.42, -0.18, 0.20, 0.25, 0.004,  -2.8, mat_kertas_2, mat_pin_merah),
    ]

    tebal_kertas = 0.0025
    for i, (kx, kz, kw, kh, lapis, sudut, mat_k, mat_p) in enumerate(daftar_kertas, start=1):
        y_kertas = -tebal_p - lapis - (tebal_kertas / 2.0)
        buat_kertas(f"Kertas_{i}", (kx, y_kertas, kz), (kw, tebal_kertas, kh), sudut, mat_k, bagian)
        buat_pin(f"Pin_{i}", kx, y_kertas - tebal_kertas / 2.0, kz + kh / 2.0 - 0.022, mat_p, bagian)

    gabung_objek(bagian, "Papan_Rekam_Medis-col")


def ekspor_glb(nama_file):
    folder = os.path.dirname(os.path.abspath(__file__))
    path_output = os.path.join(folder, nama_file)
    os.makedirs(folder, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=path_output,
        export_format='GLB',
        export_yup=True,
    )
    print("B-05 Papan Rekam Medis berhasil diekspor ke:", path_output)


if __name__ == "__main__":
    buat_papan_rekam_medis()
    ekspor_glb("papan_rekam_medis.glb")

