import os
import bpy
import bmesh

# ==========================================================
# 1. BERSIHKAN SCENE LAMA
# ==========================================================
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# ==========================================================
# 2. PENGATURAN UKURAN (Persis sama biar pintu tetap pas!)
# ==========================================================
TEBAL_DINDING = 0.22
SETENGAH_T    = TEBAL_DINDING / 2.0
TEBAL_LANTAI  = 0.25
TINGGI_RUANG  = 2.85

# Ukuran Lobi Utama & IGD
LEBAR_LOBI    = 12.0
PANJANG_LOBI  = 7.5

# Ukuran Koridor Lantai 1
LEBAR_KORIDOR   = 5.0
PANJANG_KORIDOR = 7.5

# Ukuran Lubang Pintu
LEBAR_PINTU   = 1.25
TINGGI_PINTU  = 2.10
LEBAR_KELUAR  = 2.00
TINGGI_KELUAR = 2.20

# Hitungan batas koordinat otomatis
LX = LEBAR_LOBI / 2.0
LY = PANJANG_LOBI
KX = LEBAR_KORIDOR / 2.0
KY = PANJANG_KORIDOR

# ==========================================================
# 3. MATERIAL DASAR
# ==========================================================
def buat_material(nama, warna_rgba, roughness=0.8):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = warna_rgba
        bsdf.inputs["Roughness"].default_value = roughness
    return mat

mat_lantai  = buat_material("Mat_Lantai_Koridor", (0.42, 0.44, 0.43, 1.0), roughness=0.55)
mat_dinding = buat_material("Mat_Dinding_RS",     (0.72, 0.74, 0.70, 1.0), roughness=0.88)

# ==========================================================
# 4. FUNGSI PEMBANTU GEOMETRI, GABUNG & UV KOTAK
# ==========================================================
bagian_lantai  = []
bagian_dinding = []

def buat_balok(nama, x1, x2, y1, y2, z1, z2, material, target_list):
    cx = (x1 + x2) / 2.0
    cy = (y1 + y2) / 2.0
    cz = (z1 + z2) / 2.0
    sx = abs(x2 - x1)
    sy = abs(y2 - y1)
    sz = abs(z2 - z1)

    if sx < 0.001 or sy < 0.001 or sz < 0.001:
        return None

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        obj.data.materials.append(material)
    target_list.append(obj)
    return obj


def buat_dinding_x(nama, x1, x2, y_tengah, pintu=None):
    y1 = y_tengah - SETENGAH_T
    y2 = y_tengah + SETENGAH_T

    if pintu is None:
        buat_balok(nama, x1, x2, y1, y2, 0.0, TINGGI_RUANG, mat_dinding, bagian_dinding)
        return

    px, pw, ph = pintu
    p_kiri  = px - pw / 2.0
    p_kanan = px + pw / 2.0

    buat_balok(f"{nama}_Kiri",  x1, p_kiri,  y1, y2, 0.0, TINGGI_RUANG, mat_dinding, bagian_dinding)
    buat_balok(f"{nama}_Kanan", p_kanan, x2, y1, y2, 0.0, TINGGI_RUANG, mat_dinding, bagian_dinding)
    buat_balok(f"{nama}_Atas",  p_kiri, p_kanan, y1, y2, ph, TINGGI_RUANG, mat_dinding, bagian_dinding)


def buat_dinding_y(nama, y1, y2, x_tengah, pintu=None):
    x1 = x_tengah - SETENGAH_T
    x2 = x_tengah + SETENGAH_T

    if pintu is None:
        buat_balok(nama, x1, x2, y1, y2, 0.0, TINGGI_RUANG, mat_dinding, bagian_dinding)
        return

    py, pw, ph = pintu
    p_bawah = py - pw / 2.0
    p_atas  = py + pw / 2.0

    buat_balok(f"{nama}_Bawah", x1, x2, y1, p_bawah, 0.0, TINGGI_RUANG, mat_dinding, bagian_dinding)
    buat_balok(f"{nama}_AtasY", x1, x2, p_atas, y2,  0.0, TINGGI_RUANG, mat_dinding, bagian_dinding)
    buat_balok(f"{nama}_Atas",  x1, x2, p_bawah, p_atas, ph, TINGGI_RUANG, mat_dinding, bagian_dinding)


def terapkan_uv_kotak(obj, skala=0.5):
    """Membuat UV kotak proporsional agar tekstur eksternal di Godot tidak melar."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv_layer = bm.loops.layers.uv.verify()
    for face in bm.faces:
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in face.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                u, v = co.x * skala, co.y * skala
            elif ax >= ay and ax >= az:
                u, v = co.y * skala, co.z * skala
            else:
                u, v = co.x * skala, co.z * skala
            loop[uv_layer].uv = (u, v)
    bm.to_mesh(obj.data)
    bm.free()


def gabung_objek(daftar_objek, nama_akhir, skala_uv=0.5):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in daftar_objek:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = daftar_objek[0]
    bpy.ops.object.join()
    hasil = bpy.context.active_object
    hasil.name = nama_akhir
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    terapkan_uv_kotak(hasil, skala=skala_uv)
    return hasil


# ==========================================================
# 5. BANGUN LANTAI & DINDING LOBI + KORIDOR LT. 1
# ==========================================================

# A. Bagian Lantai
buat_balok("Lantai_Lobi_IGD",    -LX - SETENGAH_T, LX + SETENGAH_T, -LY - SETENGAH_T, 0.0, -TEBAL_LANTAI, 0.0, mat_lantai, bagian_lantai)
buat_balok("Lantai_Koridor_Lt1", -KX - SETENGAH_T, KX + SETENGAH_T, 0.0, KY + SETENGAH_T,  -TEBAL_LANTAI, 0.0, mat_lantai, bagian_lantai)

# B. Bagian Dinding Lobi Utama & IGD
buat_dinding_x("Dinding_Lobi_Selatan", -LX - SETENGAH_T, LX + SETENGAH_T, y_tengah=-LY,
               pintu=(0.0, LEBAR_KELUAR, TINGGI_KELUAR))

posisi_pintu_samping = -LY * 0.45
buat_dinding_y("Dinding_Lobi_Kiri",  -LY, SETENGAH_T, x_tengah=-LX, pintu=(posisi_pintu_samping, LEBAR_PINTU, TINGGI_PINTU))
buat_dinding_y("Dinding_Lobi_Kanan", -LY, SETENGAH_T, x_tengah=LX,  pintu=(posisi_pintu_samping, LEBAR_PINTU, TINGGI_PINTU))

buat_dinding_x("Dinding_Sekat_Lobi_Kiri",  -LX, -KX + SETENGAH_T, y_tengah=0.0)
buat_dinding_x("Dinding_Sekat_Lobi_Kanan",  KX - SETENGAH_T,  LX, y_tengah=0.0)

# C. Bagian Dinding Koridor Lantai 1
buat_dinding_y("Dinding_Koridor_Kiri",  0.0, KY, x_tengah=-KX)
buat_dinding_y("Dinding_Koridor_Kanan", 0.0, KY, x_tengah=KX)
buat_dinding_x("Dinding_Koridor_Utara", -KX - SETENGAH_T, KX + SETENGAH_T, y_tengah=KY,
               pintu=(0.0, LEBAR_PINTU, TINGGI_PINTU))

# D. Gabungkan menjadi 2 objek bersih saja: Lantai_Lt1-col & Dinding_Lt1-col
lantai_obj  = gabung_objek(bagian_lantai,  "Lantai_Lt1-col",  skala_uv=0.5)
dinding_obj = gabung_objek(bagian_dinding, "Dinding_Lt1-col", skala_uv=0.5)

# ==========================================================
# 6. OTOMATIS EKSPOR KE .GLB UNTUK GODOT
# ==========================================================
output_glb = r"D:\SEMESTER 3 JTK\KOMGRAF\Praktek\GODOT 3D\Game-3D-KOMGRAF-WeSawIt\Asset\python\sahizidan\gedung_rs_lt1.glb"
os.makedirs(os.path.dirname(output_glb), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=output_glb,
    export_format='GLB',
    export_yup=True,
)
print("gedung_rs_lt1.glb berhasil dipecah jadi Lantai_Lt1-col & Dinding_Lt1-col!")