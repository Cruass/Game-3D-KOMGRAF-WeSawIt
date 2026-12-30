import os
import math
import bpy

# ==========================================================
# 1. BERSIHKAN SCENE LAMA
# ==========================================================
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# ==========================================================
# 2. PENGATURAN UKURAN RAK OBAT FARMASI (Satuan: Meter)
# ==========================================================
LEBAR_X        = 1.50   # Lebar rak kiri-kanan (-0.75 .. +0.75)
DALAM_Y        = 0.46   # Kedalaman rak depan-belakang (-0.23 .. +0.23)
TINGGI_Z       = 2.00   # Tinggi total tiang sudut
TEBAL_TIANG    = 0.045
JUMLAH_TINGKAT = 5      # 5 papan rak susun via loop Python

# ==========================================================
# 3. MATERIAL TEMA FARMASI RUMAH SAKIT TUA (Kontras)
# ==========================================================
def buat_material(nama, rgba, roughness=0.65, metallic=0.0):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat

mat_tiang = buat_material("Mat_Rak_BesiGelap",   (0.15, 0.19, 0.21, 1.0), roughness=0.48, metallic=0.80)
mat_papan = buat_material("Mat_Rak_PapanHijauRS",(0.24, 0.35, 0.33, 1.0), roughness=0.65, metallic=0.25)
mat_kaki  = buat_material("Mat_Rak_KaretKaki",   (0.07, 0.07, 0.08, 1.0), roughness=0.90)
mat_dus   = buat_material("Mat_Obat_KotakPutih", (0.76, 0.77, 0.72, 1.0), roughness=0.80)
mat_dus2  = buat_material("Mat_Obat_KotakBiru",  (0.18, 0.36, 0.52, 1.0), roughness=0.75)
mat_botol = buat_material("Mat_Obat_BotolAmber", (0.38, 0.16, 0.05, 1.0), roughness=0.25)
mat_tutup = buat_material("Mat_Obat_TutupPutih", (0.82, 0.82, 0.80, 1.0), roughness=0.50)

# ==========================================================
# 4. FUNGSI PEMBANTU GEOMETRI
# ==========================================================
def buat_balok(nama, x1, x2, y1, y2, z1, z2, material):
    cx, cy, cz = (x1 + x2) / 2.0, (y1 + y2) / 2.0, (z1 + z2) / 2.0
    sx, sy, sz = abs(x2 - x1), abs(y2 - y1), abs(z2 - z1)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    return obj


def buat_silinder(nama, lokasi, radius, tinggi, material):
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=radius, depth=tinggi, location=lokasi)
    obj = bpy.context.active_object
    obj.name = nama
    obj.data.materials.append(material)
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


# ==========================================================
# 5. BANGUN STRUKTUR RAK OBAT FARMASI
# ==========================================================
bagian = []
hx = LEBAR_X / 2.0
hy = DALAM_Y / 2.0
ht = TEBAL_TIANG / 2.0

# A. Empat Tiang Sudut + Bantalan Kaki Karet
posisi_sudut = [
    (-hx + ht, -hy + ht, "KiriDepan"),
    ( hx - ht, -hy + ht, "KananDepan"),
    (-hx + ht,  hy - ht, "KiriBelakang"),
    ( hx - ht,  hy - ht, "KananBelakang"),
]
for sx, sy, label in posisi_sudut:
    bagian.append(buat_balok(f"Kaki_{label}",  sx - ht - 0.008, sx + ht + 0.008, sy - ht - 0.008, sy + ht + 0.008, 0.0, 0.03, mat_kaki))
    bagian.append(buat_balok(f"Tiang_{label}", sx - ht, sx + ht, sy - ht, sy + ht, 0.03, TINGGI_Z, mat_tiang))

# B. Palang Penguat Belakang (2 batang horizontal agar rak kokoh)
for pz in (0.60, 1.45):
    bagian.append(buat_balok(f"Palang_Blkg_{pz}", -hx + ht, hx - ht, hy - 0.025, hy, pz - 0.015, pz + 0.015, mat_tiang))

# C. Papan Rak Susun Berulang Menggunakan Loop Python (5 Tingkat)
z_bawah = 0.14
z_atas  = TINGGI_Z - 0.08
jarak_z = (z_atas - z_bawah) / (JUMLAH_TINGKAT - 1)
tebal_papan = 0.03

for i in range(JUMLAH_TINGKAT):
    pz = z_bawah + i * jarak_z
    bagian.append(buat_balok(f"Papan_Rak_{i+1}", -hx + 0.01, hx - 0.01, -hy + 0.01, hy - 0.01,
                             pz - tebal_papan, pz, mat_papan))
    bagian.append(buat_balok(f"Bibir_Blkg_{i+1}", -hx + TEBAL_TIANG, hx - TEBAL_TIANG, hy - 0.025, hy - 0.008,
                             pz, pz + 0.045, mat_tiang))

    # D. Properti Botol & Kotak Obat di rak tingkat 2, 3, 4
    if i in (1, 2, 3):
        bagian.append(buat_balok(f"DusA_{i}", -0.58, -0.34, -0.14, 0.10, pz, pz + 0.15, mat_dus))
        bagian.append(buat_balok(f"DusB_{i}", -0.30, -0.10, -0.12, 0.08, pz, pz + 0.12, mat_dus2))
        for b in range(4):
            bx = 0.12 + b * 0.14
            by = -0.04 if (b % 2 == 0) else 0.05
            bagian.append(buat_silinder(f"Botol_{i}_{b}", (bx, by, pz + 0.065), radius=0.032, tinggi=0.13, material=mat_botol))
            bagian.append(buat_silinder(f"Tutup_{i}_{b}", (bx, by, pz + 0.140), radius=0.024, tinggi=0.022, material=mat_tutup))

rak_obj = gabung_objek(bagian, "Rak_Obat_Farmasi-col")

# ==========================================================
# 6. OTOMATIS EKSPOR KE .GLB UNTUK GODOT
# ==========================================================
output_glb = r"D:\SEMESTER 3 JTK\KOMGRAF\Praktek\GODOT 3D\Game-3D-KOMGRAF-WeSawIt\Asset\python\sahizidan\rak_obat.glb"
os.makedirs(os.path.dirname(output_glb), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=output_glb,
    export_format='GLB',
    export_yup=True,
)
print("C-04 Rak Obat Farmasi berhasil dibuat & diekspor ke:", output_glb)