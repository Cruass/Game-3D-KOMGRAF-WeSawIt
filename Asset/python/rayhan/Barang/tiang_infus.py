import os
import math
import bpy

# ==========================================================
# B-02 · TIANG INFUS
# Kaki palang datar (+ roda), tiang silinder panjang vertikal,
# lengan pengait atas, dan kantong infus balok kecil.
# Origin: (0, 0, 0) tepat di lantai (Z = 0), berdiri ke +Z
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


def buat_balok(nama, lokasi, ukuran, mat, target_list, rotasi_deg=(0.0, 0.0, 0.0)):
    rot_rad = tuple(math.radians(a) for a in rotasi_deg)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=lokasi, rotation=rot_rad)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = ukuran
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    obj.data.materials.append(mat)
    target_list.append(obj)
    return obj


def buat_silinder(nama, radius, depth, lokasi, mat, target_list, rotasi_deg=(0.0, 0.0, 0.0), vertices=18):
    rot_rad = tuple(math.radians(a) for a in rotasi_deg)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius,
        depth=depth,
        location=lokasi,
        rotation=rot_rad,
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


def buat_tiang_infus():
    bersihkan_scene()

    mat_stainless = buat_material("Mat_Infus_Stainless", (0.74, 0.77, 0.79, 1.0), metallic=0.88, roughness=0.26)
    mat_hitam     = buat_material("Mat_Infus_Hitam",     (0.10, 0.10, 0.11, 1.0), metallic=0.10, roughness=0.82)
    mat_kantong   = buat_material("Mat_Kantong_Infus",   (0.76, 0.88, 0.92, 1.0), metallic=0.00, roughness=0.22)
    mat_label     = buat_material("Mat_Label_Infus",     (0.92, 0.93, 0.90, 1.0), metallic=0.00, roughness=0.65)
    mat_selang    = buat_material("Mat_Selang_Infus",    (0.84, 0.90, 0.90, 1.0), metallic=0.00, roughness=0.30)

    bagian = []

    # 1. Kaki palang datar berbentuk '+' (lebar 0.54 m) + 4 roda kecil menyentuh Z = 0
    panjang_kaki = 0.54
    z_kaki       = 0.068
    radius_roda  = 0.026

    buat_balok("Kaki_Palang_X", (0.0, 0.0, z_kaki), (panjang_kaki, 0.036, 0.026), mat_stainless, bagian)
    buat_balok("Kaki_Palang_Y", (0.0, 0.0, z_kaki), (0.036, panjang_kaki, 0.026), mat_stainless, bagian)
    buat_silinder("Hub_Bawah", 0.032, 0.055, (0.0, 0.0, z_kaki + 0.020), mat_hitam, bagian)

    ujung = panjang_kaki / 2.0 - 0.02
    for i, (rx, ry) in enumerate([(-ujung, 0.0), (ujung, 0.0), (0.0, -ujung), (0.0, ujung)], start=1):
        # Poros roda
        buat_silinder(f"Poros_Roda_{i}", 0.008, 0.030, (rx, ry, z_kaki - 0.025), mat_hitam, bagian)
        # Roda kecil menyentuh lantai Z = 0
        buat_silinder(f"Roda_{i}", radius_roda, 0.018, (rx, ry, radius_roda), mat_hitam, bagian, rotasi_deg=(90.0, 0.0, 0.0))

    # 2. Tiang silinder panjang vertikal (2 tingkat teleskopik, total ~1.88 m)
    tinggi_bawah = 1.08
    tinggi_atas  = 0.72
    z_awal_bawah = z_kaki + 0.03
    z_sambung    = z_awal_bawah + tinggi_bawah
    z_puncak     = z_sambung + tinggi_atas

    buat_silinder("Tiang_Bawah", 0.015, tinggi_bawah, (0.0, 0.0, z_awal_bawah + tinggi_bawah / 2.0), mat_stainless, bagian)
    buat_silinder("Cincin_Pengunci", 0.022, 0.050, (0.0, 0.0, z_sambung), mat_hitam, bagian)
    buat_silinder("Tiang_Atas", 0.010, tinggi_atas, (0.0, 0.0, z_sambung + tinggi_atas / 2.0), mat_stainless, bagian)
    buat_silinder("Tutup_Puncak", 0.014, 0.024, (0.0, 0.0, z_puncak + 0.008), mat_hitam, bagian)

    # 3. Lengan pengait atas (kiri & kanan dengan kait ujung)
    lebar_lengan = 0.34
    z_lengan     = z_puncak - 0.02
    buat_silinder("Lengan_Palang", 0.006, lebar_lengan, (0.0, 0.0, z_lengan), mat_stainless, bagian, rotasi_deg=(0.0, 90.0, 0.0))

    for sisi, label in [(-1, "Kiri"), (1, "Kanan")]:
        ux = sisi * (lebar_lengan / 2.0)
        # Ujung pengait melengkung ke bawah lalu naik sedikit
        buat_silinder(f"Kait_Turun_{label}", 0.005, 0.045, (ux, 0.0, z_lengan - 0.020), mat_stainless, bagian)
        buat_silinder(f"Kait_Ujung_{label}", 0.005, 0.035, (ux + sisi * 0.012, 0.0, z_lengan - 0.032), mat_stainless, bagian, rotasi_deg=(0.0, sisi * -35.0, 0.0))

    # 4. Kantong infus balok kecil menggantung di lengan kanan (X = +0.15)
    kx = 0.15
    z_kantong_atas = z_lengan - 0.04
    # Tali / leher gantung
    buat_balok("Gantungan_Kantong", (kx, 0.0, z_kantong_atas - 0.015), (0.028, 0.008, 0.035), mat_kantong, bagian)
    # Kantong infus balok kecil
    z_kantong_tengah = z_kantong_atas - 0.115
    buat_balok("Kantong_Infus", (kx, 0.0, z_kantong_tengah), (0.090, 0.034, 0.175), mat_kantong, bagian)
    # Label medis di sisi depan (-Y) kantong
    buat_balok("Label_Kantong", (kx, -0.0185, z_kantong_tengah + 0.010), (0.064, 0.003, 0.085), mat_label, bagian)
    # Tabung tetesan (drip chamber) di bawah kantong
    buat_silinder("Drip_Chamber", 0.009, 0.055, (kx, 0.0, z_kantong_tengah - 0.115), mat_selang, bagian)
    # Selang infus tipis turun rapi
    buat_silinder("Selang_Infus", 0.0035, 0.65, (kx - 0.025, 0.0, z_kantong_tengah - 0.44), mat_selang, bagian, rotasi_deg=(0.0, 4.0, 0.0))

    gabung_objek(bagian, "Tiang_Infus-col")


def ekspor_glb(nama_file):
    folder = os.path.dirname(os.path.abspath(__file__))
    path_output = os.path.join(folder, nama_file)
    os.makedirs(folder, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=path_output,
        export_format='GLB',
        export_yup=True,
    )
    print("B-02 Tiang Infus berhasil diekspor ke:", path_output)


if __name__ == "__main__":
    buat_tiang_infus()
    ekspor_glb("tiang_infus.glb")

