import os
import math
import bpy

# ==========================================================
# 1. BERSIHKAN SCENE LAMA
# ==========================================================
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# ==========================================================
# 2. PENGATURAN UKURAN MEJA RESEPSIONIS RS (Satuan: Meter)
#    Depan meja (menghadap pengunjung) = arah -Y (di Godot = +Z)
#    Belakang meja (area perawat)      = arah +Y (di Godot = -Z)
# ==========================================================
LEBAR_X        = 2.40   # Total lebar kiri-kanan (-1.20 .. +1.20)
DALAM_Y        = 0.85   # Kedalaman depan-belakang (-0.425 .. +0.425)
TINGGI_SEKAT   = 1.12   # Tinggi puncak loket depan
TINGGI_KERJA   = 0.78   # Tinggi meja tulis di bagian dalam perawat
TINGGI_PLINTH  = 0.08   # Kaki/alas bawah gelap
TEBAL_PAPAN    = 0.05

# ==========================================================
# 3. MATERIAL TEMA RUMAH SAKIT TUA (Serasi dengan Pintu & Dinding)
# ==========================================================
def buat_material(nama, rgba, roughness=0.75, metallic=0.0):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat

mat_badan  = buat_material("Mat_Meja_KayuTua",    (0.26, 0.17, 0.11, 1.0), roughness=0.72)
mat_alas   = buat_material("Mat_Meja_TopGelap",   (0.13, 0.15, 0.15, 1.0), roughness=0.42)
mat_hijau  = buat_material("Mat_Meja_LisHijauRS", (0.20, 0.35, 0.31, 1.0), roughness=0.68)
mat_plinth = buat_material("Mat_Meja_Plinth",     (0.08, 0.09, 0.09, 1.0), roughness=0.85)
mat_logam  = buat_material("Mat_Meja_Gagang",     (0.62, 0.64, 0.63, 1.0), roughness=0.32, metallic=0.88)
mat_palang = buat_material("Mat_Meja_PalangRS",   (0.62, 0.11, 0.09, 1.0), roughness=0.55)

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


def buat_silinder(nama, lokasi, rotasi_deg, radius, panjang, material):
    rot_rad = tuple(math.radians(a) for a in rotasi_deg)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16, radius=radius, depth=panjang, location=lokasi, rotation=rot_rad
    )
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
# 5. BANGUN STRUKTUR MEJA PERAWAT / RESEPSIONIS
# ==========================================================
bagian = []
hx = LEBAR_X / 2.0
hy = DALAM_Y / 2.0
z_top_sekat = TINGGI_SEKAT - TEBAL_PAPAN  # 1.07 m (di bawah papan alas atas)

# A. Alas bawah (plinth) sedikit menjorok ke dalam agar kokoh
bagian.append(buat_balok("Plinth_Bawah", -hx + 0.04, hx - 0.04, -hy + 0.04, hy - 0.04, 0.0, TINGGI_PLINTH, mat_plinth))

# B. Sekat papan depan tinggi (-Y, menghadap pengunjung)
bagian.append(buat_balok("Sekat_Depan", -hx, hx, -hy, -hy + 0.08, TINGGI_PLINTH, z_top_sekat, mat_badan))

# C. Dinding samping kiri & kanan (tinggi menyambung sekat depan di bagian depan,
#    turun ke tinggi meja kerja di bagian belakang)
bagian.append(buat_balok("Samping_Kiri_Depan",  -hx, -hx + 0.06, -hy + 0.08, -hy + 0.34, TINGGI_PLINTH, z_top_sekat, mat_badan))
bagian.append(buat_balok("Samping_Kanan_Depan",  hx - 0.06, hx,  -hy + 0.08, -hy + 0.34, TINGGI_PLINTH, z_top_sekat, mat_badan))
bagian.append(buat_balok("Samping_Kiri_Belakang",  -hx, -hx + 0.06, -hy + 0.34, hy, TINGGI_PLINTH, TINGGI_KERJA - TEBAL_PAPAN, mat_badan))
bagian.append(buat_balok("Samping_Kanan_Belakang",  hx - 0.06, hx,  -hy + 0.34, hy, TINGGI_PLINTH, TINGGI_KERJA - TEBAL_PAPAN, mat_badan))

# D. Alas atas loket (counter top) di puncak sekat depan — menjorok keluar 3 cm
bagian.append(buat_balok("Alas_Atas_Loket", -hx - 0.03, hx + 0.03, -hy - 0.03, -hy + 0.34,
                         z_top_sekat, TINGGI_SEKAT, mat_alas))

# E. Permukaan meja kerja bagian dalam perawat (Z = 0.73 .. 0.78)
bagian.append(buat_balok("Meja_Kerja_Dalam", -hx + 0.06, hx - 0.06, -hy + 0.08, hy,
                         TINGGI_KERJA - TEBAL_PAPAN, TINGGI_KERJA, mat_alas))

# F. Kabinet 2 Laci di sisi kanan bawah meja kerja (menghadap ke belakang / perawat +Y)
kab_x1 = hx - 0.62
kab_x2 = hx - 0.06
bagian.append(buat_balok("Kabinet_Laci", kab_x1, kab_x2, -hy + 0.12, hy - 0.04,
                         TINGGI_PLINTH, TINGGI_KERJA - TEBAL_PAPAN, mat_badan))
# 2 muka laci + gagang silinder horizontal
for idx, (lz1, lz2) in enumerate([(0.14, 0.40), (0.43, 0.69)]):
    bagian.append(buat_balok(f"Muka_Laci_{idx+1}", kab_x1 + 0.03, kab_x2 - 0.03, hy - 0.04, hy - 0.015,
                             lz1, lz2, mat_hijau))
    bagian.append(buat_silinder(f"Gagang_Laci_{idx+1}", ((kab_x1 + kab_x2) / 2.0, hy + 0.005, (lz1 + lz2) / 2.0),
                                (0, 90, 0), radius=0.008, panjang=0.14, material=mat_logam))

# G. Aksen dekorasi depan loket (-Y): 2 garis lis hijau RS + tanda palang medis di tengah
bagian.append(buat_balok("Lis_Hijau_Bawah", -hx + 0.04, hx - 0.04, -hy - 0.015, -hy, 0.20, 0.32, mat_hijau))
bagian.append(buat_balok("Lis_Hijau_Atas",  -hx + 0.04, hx - 0.04, -hy - 0.015, -hy, 0.90, 0.96, mat_hijau))

# Tanda palang medis (2 balok bersilang) di tengah depan sekat loket
z_palang = 0.60
bagian.append(buat_balok("Palang_Vertikal",   -0.045, 0.045, -hy - 0.02, -hy, z_palang - 0.14, z_palang + 0.14, mat_palang))
bagian.append(buat_balok("Palang_Horizontal", -0.14,  0.14,  -hy - 0.02, -hy, z_palang - 0.045, z_palang + 0.045, mat_palang))

meja_obj = gabung_objek(bagian, "Meja_Perawat-col")

# ==========================================================
# 6. OTOMATIS EKSPOR KE .GLB UNTUK GODOT
# ==========================================================
output_glb = r"D:\SEMESTER 3 JTK\KOMGRAF\Praktek\GODOT 3D\Game-3D-KOMGRAF-WeSawIt\Asset\python\sahizidan\meja_resepsionis.glb"
os.makedirs(os.path.dirname(output_glb), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=output_glb,
    export_format='GLB',
    export_yup=True,
)
print("C-03 Meja Perawat / Resepsionis berhasil dibuat & diekspor ke:", output_glb)