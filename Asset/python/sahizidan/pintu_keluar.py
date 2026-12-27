import os
import math
import bpy

# ==========================================================
# 1. BERSIHKAN SCENE LAMA
# ==========================================================
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# ==========================================================
# 2. UKURAN PINTU KELUAR UTAMA (Pas dengan gedung_rs_lt1.py: 2.00 x 2.20 m)
# ==========================================================
LEBAR_TOTAL   = 2.00   # Pas dengan LEBAR_KELUAR di gedung_rs_lt1.py
TINGGI_TOTAL  = 2.20   # Pas dengan TINGGI_KELUAR di gedung_rs_lt1.py
TEBAL_KUSEN_Y = 0.26   # Menjepit dinding 0.22 m dengan rapi
LEBAR_KUSEN   = 0.08   # Kusen besi lebih kokoh untuk pintu ganda

TINGGI_DAUN   = TINGGI_TOTAL - LEBAR_KUSEN - 0.01  # 2.11 m
TEBAL_DAUN    = 0.06
CELAH_TENGAH  = 0.01   # Celah tipis pemisah daun kiri & kanan

# Ukuran jendela vertikal khas pintu ganda IGD RS
JENDELA_LEBAR = 0.34
JENDELA_Z1    = 1.10
JENDELA_Z2    = 1.92

# ==========================================================
# 3. MATERIAL TEMA RUMAH SAKIT TUA (Serasi dengan pintu_bangsal.py)
# ==========================================================
def buat_material(nama, rgba, roughness=0.75, metallic=0.0, alpha=1.0):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Alpha"].default_value = alpha
    return mat

mat_kusen = buat_material("Mat_Kusen_Keluar_RS",  (0.16, 0.19, 0.19, 1.0), roughness=0.65, metallic=0.45)
mat_daun  = buat_material("Mat_Daun_Keluar_RS",   (0.24, 0.35, 0.33, 1.0), roughness=0.70, metallic=0.10)
mat_karet = buat_material("Mat_Karet_Keluar",     (0.07, 0.08, 0.08, 1.0), roughness=0.85)
mat_logam = buat_material("Mat_Besi_PushBar_RS",  (0.60, 0.62, 0.61, 1.0), roughness=0.32, metallic=0.88)
mat_merah = buat_material("Mat_Aksen_Darurat_RS", (0.55, 0.12, 0.10, 1.0), roughness=0.55, metallic=0.20)
mat_kaca  = buat_material("Mat_Kaca_Keluar_RS",   (0.50, 0.64, 0.62, 1.0), roughness=0.18, metallic=0.05, alpha=0.35)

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
        vertices=18, radius=radius, depth=panjang, location=lokasi, rotation=rot_rad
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
# 5. BAGIAN A: KUSEN PINTU GANDA TERPISAH (Kusen_Pintu_Keluar-col)
# ==========================================================
bagian_kusen = []
hx = LEBAR_TOTAL / 2.0
hy = TEBAL_KUSEN_Y / 2.0

bagian_kusen.append(buat_balok("Kusen_Kiri",  -hx, -hx + LEBAR_KUSEN, -hy, hy, 0.0, TINGGI_TOTAL, mat_kusen))
bagian_kusen.append(buat_balok("Kusen_Kanan",  hx - LEBAR_KUSEN, hx,  -hy, hy, 0.0, TINGGI_TOTAL, mat_kusen))
bagian_kusen.append(buat_balok("Kusen_Atas",  -hx + LEBAR_KUSEN, hx - LEBAR_KUSEN, -hy, hy,
                               TINGGI_TOTAL - LEBAR_KUSEN, TINGGI_TOTAL, mat_kusen))

kusen_obj = gabung_objek(bagian_kusen, "Kusen_Pintu_Keluar-col")

# ==========================================================
# 6. BAGIAN B: DUA DAUN PINTU GANDA + PUSH BAR + GAGANG LUAR
# ==========================================================
bagian_daun = []
bagian_kaca = []
dy = TEBAL_DAUN / 2.0
batas_dalam = hx - LEBAR_KUSEN - 0.005   # 0.915 m

# Loop untuk membangun daun kiri (-1) dan daun kanan (+1) secara simetris
for sisi, label in [(-1, "Kiri"), (1, "Kanan")]:
    if sisi == -1:
        x_luar, x_tengah = -batas_dalam, -CELAH_TENGAH / 2.0
        x1, x2 = x_luar, x_tengah
    else:
        x_tengah, x_luar = CELAH_TENGAH / 2.0, batas_dalam
        x1, x2 = x_tengah, x_luar

    cx = (x1 + x2) / 2.0
    jx1 = cx - JENDELA_LEBAR / 2.0
    jx2 = cx + JENDELA_LEBAR / 2.0

    # 1) Panel daun pintu mengelilingi jendela vertikal
    bagian_daun.append(buat_balok(f"Daun_{label}_Bawah", x1, x2, -dy, dy, 0.0, JENDELA_Z1, mat_daun))
    bagian_daun.append(buat_balok(f"Daun_{label}_Atas",  x1, x2, -dy, dy, JENDELA_Z2, TINGGI_DAUN, mat_daun))
    bagian_daun.append(buat_balok(f"Daun_{label}_Sisi1", x1, jx1, -dy, dy, JENDELA_Z1, JENDELA_Z2, mat_daun))
    bagian_daun.append(buat_balok(f"Daun_{label}_Sisi2", jx2, x2, -dy, dy, JENDELA_Z1, JENDELA_Z2, mat_daun))

    # 2) Bingkai karet hitam jendela
    lis_t = 0.025
    lis_y = dy + 0.008
    bagian_daun.append(buat_balok(f"Lis_{label}_Bawah", jx1 - lis_t, jx2 + lis_t, -lis_y, lis_y, JENDELA_Z1 - lis_t, JENDELA_Z1, mat_karet))
    bagian_daun.append(buat_balok(f"Lis_{label}_Atas",  jx1 - lis_t, jx2 + lis_t, -lis_y, lis_y, JENDELA_Z2, JENDELA_Z2 + lis_t, mat_karet))
    bagian_daun.append(buat_balok(f"Lis_{label}_Kiri",  jx1 - lis_t, jx1,         -lis_y, lis_y, JENDELA_Z1, JENDELA_Z2, mat_karet))
    bagian_daun.append(buat_balok(f"Lis_{label}_Kanan", jx2, jx2 + lis_t,         -lis_y, lis_y, JENDELA_Z1, JENDELA_Z2, mat_karet))

    # 3) Pelat besi tendang (kickplate) bawah depan & belakang
    kp_y = dy + 0.004
    bagian_daun.append(buat_balok(f"Kick_{label}_Depan",    x1 + 0.03, x2 - 0.03, -kp_y, -dy, 0.02, 0.42, mat_logam))
    bagian_daun.append(buat_balok(f"Kick_{label}_Belakang", x1 + 0.03, x2 - 0.03,  dy,  kp_y, 0.02, 0.42, mat_logam))

    # 4) Push Bar / Palang Dorong Darurat di sisi DALAM Lobi (+Y)
    pb_z = 0.96
    pb_lebar = 0.64
    bagian_daun.append(buat_balok(f"Duduk_PB1_{label}", cx - 0.30, cx - 0.24, dy, dy + 0.06, pb_z - 0.035, pb_z + 0.035, mat_merah))
    bagian_daun.append(buat_balok(f"Duduk_PB2_{label}", cx + 0.24, cx + 0.30, dy, dy + 0.06, pb_z - 0.035, pb_z + 0.035, mat_merah))
    bagian_daun.append(buat_silinder(f"Palang_PB_{label}", (cx, dy + 0.06, pb_z), (0, 90, 0),
                                     radius=0.018, panjang=pb_lebar, material=mat_logam))

    # 5) Gagang Tarik Vertikal di sisi LUAR (-Y) dekat tengah pintu
    gx = sisi * 0.14
    bagian_daun.append(buat_silinder(f"Gagang_Luar_{label}", (gx, -(dy + 0.055), 1.02), (0, 0, 0),
                                     radius=0.014, panjang=0.38, material=mat_logam))
    bagian_daun.append(buat_silinder(f"Penyangga_Atas_{label}",  (gx, -(dy + 0.028), 1.18), (90, 0, 0),
                                     radius=0.010, panjang=0.06, material=mat_logam))
    bagian_daun.append(buat_silinder(f"Penyangga_Bawah_{label}", (gx, -(dy + 0.028), 0.86), (90, 0, 0),
                                     radius=0.010, panjang=0.06, material=mat_logam))

    # 6) Panel Kaca Jendela
    bagian_kaca.append(buat_balok(f"Kaca_{label}", jx1, jx2, -0.005, 0.005, JENDELA_Z1, JENDELA_Z2, mat_kaca))

daun_obj = gabung_objek(bagian_daun, "Daun_Pintu_Keluar-col")
kaca_obj = gabung_objek(bagian_kaca, "Kaca_Pintu_Keluar")
kaca_obj.parent = daun_obj

# ==========================================================
# 7. OTOMATIS EKSPOR KE .GLB UNTUK GODOT
# ==========================================================
output_glb = r"D:\SEMESTER 3 JTK\KOMGRAF\Praktek\GODOT 3D\Game-3D-KOMGRAF-WeSawIt\Asset\python\sahizidan\pintu_keluar.glb"
os.makedirs(os.path.dirname(output_glb), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=output_glb,
    export_format='GLB',
    export_yup=True,
)
print("Pintu Keluar Utama RS berhasil dibuat & diekspor ke:", output_glb)