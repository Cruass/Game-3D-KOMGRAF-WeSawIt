import os
import math
import bpy

# ==========================================================
# 1. BERSIHKAN SCENE LAMA
# ==========================================================
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# ==========================================================
# 2. UKURAN PINTU (Pas dengan lubang gedung_rs_lt1.py: 1.25 x 2.10 m)
# ==========================================================
LEBAR_TOTAL   = 1.25   # Pas dengan LEBAR_PINTU di gedung_rs_lt1.py
TINGGI_TOTAL  = 2.10   # Pas dengan TINGGI_PINTU di gedung_rs_lt1.py
TEBAL_KUSEN_Y = 0.26   # Sedikit lebih tebal dari tembok (0.22 m) biar ada lis
LEBAR_KUSEN   = 0.07   # Lebar batang kusen kiri, kanan, atas

# Ukuran daun pintu di dalam kusen (celah tipis 5 mm)
LEBAR_DAUN    = LEBAR_TOTAL - (2 * LEBAR_KUSEN) - 0.01   # 1.10 m
TINGGI_DAUN   = TINGGI_TOTAL - LEBAR_KUSEN - 0.01        # 2.02 m
TEBAL_DAUN    = 0.06

# Ukuran jendela kaca intip khas pintu bangsal RS
JENDELA_LEBAR = 0.34
JENDELA_Z1    = 1.22
JENDELA_Z2    = 1.78

# ==========================================================
# 3. MATERIAL TEMA RUMAH SAKIT TUA (Kompatibel Blender 4.3)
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

mat_kusen = buat_material("Mat_Kusen_Besi_RS",  (0.20, 0.23, 0.22, 1.0), roughness=0.70, metallic=0.35)
mat_daun  = buat_material("Mat_Daun_Hijau_RS",  (0.32, 0.43, 0.39, 1.0), roughness=0.72, metallic=0.05)
mat_karet = buat_material("Mat_Karet_Jendela",  (0.08, 0.09, 0.09, 1.0), roughness=0.85)
mat_logam = buat_material("Mat_Besi_Gagang_RS", (0.58, 0.60, 0.59, 1.0), roughness=0.35, metallic=0.85)
mat_kaca  = buat_material("Mat_Kaca_Kotor_RS",  (0.55, 0.68, 0.65, 1.0), roughness=0.18, metallic=0.05, alpha=0.35)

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
# 5. BAGIAN A: KUSEN PINTU TERPISAH (Kusen_Pintu-col)
# ==========================================================
bagian_kusen = []
hx = LEBAR_TOTAL / 2.0
hy = TEBAL_KUSEN_Y / 2.0

bagian_kusen.append(buat_balok("Kusen_Kiri",  -hx, -hx + LEBAR_KUSEN, -hy, hy, 0.0, TINGGI_TOTAL, mat_kusen))
bagian_kusen.append(buat_balok("Kusen_Kanan",  hx - LEBAR_KUSEN, hx,  -hy, hy, 0.0, TINGGI_TOTAL, mat_kusen))
bagian_kusen.append(buat_balok("Kusen_Atas",  -hx + LEBAR_KUSEN, hx - LEBAR_KUSEN, -hy, hy,
                               TINGGI_TOTAL - LEBAR_KUSEN, TINGGI_TOTAL, mat_kusen))

kusen_obj = gabung_objek(bagian_kusen, "Kusen_Pintu-col")

# ==========================================================
# 6. BAGIAN B: PANEL DAUN PINTU BERJENDELA + GAGANG SILINDER
# ==========================================================
bagian_daun = []
dx = LEBAR_DAUN / 2.0
dy = TEBAL_DAUN / 2.0
jx = JENDELA_LEBAR / 2.0

# Panel daun pintu mengelilingi jendela kecil
bagian_daun.append(buat_balok("Daun_Bawah", -dx, dx, -dy, dy, 0.0, JENDELA_Z1, mat_daun))
bagian_daun.append(buat_balok("Daun_Atas",  -dx, dx, -dy, dy, JENDELA_Z2, TINGGI_DAUN, mat_daun))
bagian_daun.append(buat_balok("Daun_Kiri",  -dx, -jx, -dy, dy, JENDELA_Z1, JENDELA_Z2, mat_daun))
bagian_daun.append(buat_balok("Daun_Kanan",  jx,  dx, -dy, dy, JENDELA_Z1, JENDELA_Z2, mat_daun))

# Bingkai karet hitam mengelilingi jendela kecil
lis_t = 0.025
lis_y = dy + 0.008
bagian_daun.append(buat_balok("Lis_Bawah", -jx - lis_t, jx + lis_t, -lis_y, lis_y, JENDELA_Z1 - lis_t, JENDELA_Z1, mat_karet))
bagian_daun.append(buat_balok("Lis_Atas",  -jx - lis_t, jx + lis_t, -lis_y, lis_y, JENDELA_Z2, JENDELA_Z2 + lis_t, mat_karet))
bagian_daun.append(buat_balok("Lis_Kiri",  -jx - lis_t, -jx,        -lis_y, lis_y, JENDELA_Z1, JENDELA_Z2, mat_karet))
bagian_daun.append(buat_balok("Lis_Kanan",  jx, jx + lis_t,         -lis_y, lis_y, JENDELA_Z1, JENDELA_Z2, mat_karet))

# Pelat besi tendang (kickplate) bawah daun pintu depan & belakang
kp_y = dy + 0.004
bagian_daun.append(buat_balok("Kickplate_Depan",    -dx + 0.03, dx - 0.03, -kp_y, -dy, 0.02, 0.38, mat_logam))
bagian_daun.append(buat_balok("Kickplate_Belakang", -dx + 0.03, dx - 0.03,  dy,  kp_y, 0.02, 0.38, mat_logam))

# Gagang Pintu Silinder (kanan pintu, tinggi 0.98 m, depan & belakang)
gx = dx - 0.11
gz = 0.98
bagian_daun.append(buat_balok("Pelat_Gagang_Depan",    gx - 0.025, gx + 0.025, -dy - 0.008, -dy, gz - 0.09, gz + 0.04, mat_logam))
bagian_daun.append(buat_balok("Pelat_Gagang_Belakang", gx - 0.025, gx + 0.025,  dy, dy + 0.008,  gz - 0.09, gz + 0.04, mat_logam))
bagian_daun.append(buat_silinder("Poros_Gagang", (gx, 0.0, gz), (90, 0, 0), radius=0.012, panjang=TEBAL_DAUN + 0.12, material=mat_logam))
bagian_daun.append(buat_silinder("Tuas_Depan",    (gx - 0.065, -(dy + 0.06), gz), (0, 90, 0), radius=0.013, panjang=0.14, material=mat_logam))
bagian_daun.append(buat_silinder("Tuas_Belakang", (gx - 0.065,  (dy + 0.06), gz), (0, 90, 0), radius=0.013, panjang=0.14, material=mat_logam))

daun_obj = gabung_objek(bagian_daun, "Daun_Pintu-col")

# ==========================================================
# 7. BAGIAN C: KACA JENDELA (Child dari Daun_Pintu-col)
# ==========================================================
kaca_obj = buat_balok("Kaca_Jendela_Pintu", -jx, jx, -0.005, 0.005, JENDELA_Z1, JENDELA_Z2, mat_kaca)
kaca_obj.parent = daun_obj

# ==========================================================
# 8. OTOMATIS EKSPOR KE .GLB UNTUK GODOT
# ==========================================================
output_glb = r"D:\SEMESTER 3 JTK\KOMGRAF\Praktek\GODOT 3D\Game-3D-KOMGRAF-WeSawIt\Asset\python\sahizidan\pintu_bangsal.glb"
os.makedirs(os.path.dirname(output_glb), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=output_glb,
    export_format='GLB',
    export_yup=True,
)
print("C-01 Pintu Bangsal berhasil dibuat & diekspor ke:", output_glb)