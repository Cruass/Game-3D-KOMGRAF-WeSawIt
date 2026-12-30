import os
import math
import bpy

# ==========================================================
# 1. BERSIHKAN SCENE LAMA
# ==========================================================
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# ==========================================================
# 2. PENGATURAN UKURAN RANJANG PASIEN RS (Satuan: Meter)
#    Kepala ranjang = +Y | Kaki ranjang = -Y
# ==========================================================
LEBAR_X        = 0.96   # Lebar ranjang (-0.48 .. +0.48)
PANJANG_Y      = 2.10   # Panjang ranjang (-1.05 .. +1.05)
TINGGI_RANGKA  = 0.54   # Tinggi dudukan kasur
TEBAL_KASUR    = 0.18   # Puncak kasur di Z = 0.72 m
TINGGI_KEPALA  = 1.20   # Tinggi papan kepala ranjang (+Y)
TINGGI_KAKI    = 0.96   # Tinggi papan kaki ranjang (-Y)
RADIUS_PIPA    = 0.022

# ==========================================================
# 3. MATERIAL TEMA RUMAH SAKIT TUA (Kontras dari dinding)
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

mat_pipa    = buat_material("Mat_Ranjang_PipaBesi",  (0.42, 0.45, 0.44, 1.0), roughness=0.40, metallic=0.82)
mat_papan   = buat_material("Mat_Ranjang_PapanRS",   (0.28, 0.36, 0.34, 1.0), roughness=0.65, metallic=0.15)
mat_kasur   = buat_material("Mat_Ranjang_KasurVinil",(0.20, 0.30, 0.33, 1.0), roughness=0.60)
mat_bantal  = buat_material("Mat_Ranjang_Bantal",    (0.68, 0.67, 0.61, 1.0), roughness=0.88)
mat_selimut = buat_material("Mat_Ranjang_Selimut",   (0.22, 0.36, 0.30, 1.0), roughness=0.90)
mat_roda    = buat_material("Mat_Ranjang_RodaHitam", (0.08, 0.08, 0.09, 1.0), roughness=0.85)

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
# 5. BANGUN STRUKTUR RANJANG PASIEN RS
# ==========================================================
bagian = []
hx = LEBAR_X / 2.0      # 0.48
hy = PANJANG_Y / 2.0    # 1.05
r_roda = 0.055

# A. 4 Tiang Pipa Silinder Sudut + 4 Roda Ranjang RS
for sx, label_x in [(-hx, "Kiri"), (hx, "Kanan")]:
    bagian.append(buat_silinder(f"Tiang_Kepala_{label_x}", (sx,  hy, (TINGGI_KEPALA + r_roda * 2) / 2.0),
                                (0, 0, 0), RADIUS_PIPA, TINGGI_KEPALA - r_roda * 2, mat_pipa))
    bagian.append(buat_silinder(f"Tiang_Kaki_{label_x}",   (sx, -hy, (TINGGI_KAKI + r_roda * 2) / 2.0),
                                (0, 0, 0), RADIUS_PIPA, TINGGI_KAKI - r_roda * 2, mat_pipa))
    for sy, label_y in [(-hy, "Kaki"), (hy, "Kepala")]:
        bagian.append(buat_silinder(f"Roda_{label_x}_{label_y}", (sx, sy, r_roda),
                                    (0, 90, 0), r_roda, 0.036, mat_roda))

# B. Rangka Pipa Silinder Horizontal
for sx in (-hx, hx):
    bagian.append(buat_silinder(f"Rangka_Y_Atas_{sx}",  (sx, 0.0, TINGGI_RANGKA - 0.03), (90, 0, 0), RADIUS_PIPA, PANJANG_Y, mat_pipa))
    bagian.append(buat_silinder(f"Rangka_Y_Bawah_{sx}", (sx, 0.0, 0.24),                 (90, 0, 0), 0.016,       PANJANG_Y, mat_pipa))

bagian.append(buat_silinder("Palang_Kepala_Atas",  (0.0,  hy, TINGGI_KEPALA), (0, 90, 0), RADIUS_PIPA, LEBAR_X + 0.04, mat_pipa))
bagian.append(buat_silinder("Palang_Kepala_Bawah", (0.0,  hy, 0.24),          (0, 90, 0), 0.016,       LEBAR_X,        mat_pipa))
bagian.append(buat_silinder("Palang_Kaki_Atas",    (0.0, -hy, TINGGI_KAKI),   (0, 90, 0), RADIUS_PIPA, LEBAR_X + 0.04, mat_pipa))
bagian.append(buat_silinder("Palang_Kaki_Bawah",   (0.0, -hy, 0.24),          (0, 90, 0), 0.016,       LEBAR_X,        mat_pipa))

bagian.append(buat_balok("Alas_Kasur_Besi", -hx, hx, -hy + 0.02, hy - 0.02, TINGGI_RANGKA - 0.04, TINGGI_RANGKA, mat_pipa))

# C. Papan Kepala (+Y) & Papan Kaki (-Y) Ranjang
bagian.append(buat_balok("Papan_Kepala", -hx + 0.02, hx - 0.02,  hy - 0.02,  hy + 0.02, TINGGI_RANGKA, TINGGI_KEPALA - 0.03, mat_papan))
bagian.append(buat_balok("Papan_Kaki",   -hx + 0.02, hx - 0.02, -hy - 0.02, -hy + 0.02, TINGGI_RANGKA, TINGGI_KAKI - 0.03,   mat_papan))

# D. Pagar Pengaman Samping Ranjang
for sx, label in [(-hx - 0.02, "Kiri"), (hx + 0.02, "Kanan")]:
    bagian.append(buat_silinder(f"Rail_Atas_{label}",   (sx, 0.20, 0.90), (90, 0, 0), 0.013, 1.10, mat_pipa))
    bagian.append(buat_silinder(f"Rail_Tengah_{label}", (sx, 0.20, 0.72), (90, 0, 0), 0.011, 1.10, mat_pipa))
    for ry in (-0.32, 0.20, 0.72):
        bagian.append(buat_silinder(f"Tiang_Rail_{label}_{ry}", (sx, ry, 0.71), (0, 0, 0), 0.011, 0.38, mat_pipa))

# E. Balok Kasur + Bantal + Selimut Lipat
z_kasur_atas = TINGGI_RANGKA + TEBAL_KASUR  # 0.72 m
bagian.append(buat_balok("Kasur_Utama",   -hx + 0.03, hx - 0.03, -hy + 0.04, hy - 0.04, TINGGI_RANGKA, z_kasur_atas, mat_kasur))
bagian.append(buat_balok("Bantal_Pasien", -0.30, 0.30, 0.62, 0.95, z_kasur_atas, z_kasur_atas + 0.11, mat_bantal))
bagian.append(buat_balok("Selimut_Lipat", -hx + 0.02, hx - 0.02, -hy + 0.05, -0.35, z_kasur_atas, z_kasur_atas + 0.04, mat_selimut))

ranjang_obj = gabung_objek(bagian, "Ranjang_Pasien-col")

# ==========================================================
# 6. OTOMATIS EKSPOR KE .GLB UNTUK GODOT
# ==========================================================
output_glb = r"D:\SEMESTER 3 JTK\KOMGRAF\Praktek\GODOT 3D\Game-3D-KOMGRAF-WeSawIt\Asset\python\sahizidan\ranjang_pasien.glb"
os.makedirs(os.path.dirname(output_glb), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=output_glb,
    export_format='GLB',
    export_yup=True,
)
print("C-02 Ranjang Pasien berhasil dibuat & diekspor ke:", output_glb)