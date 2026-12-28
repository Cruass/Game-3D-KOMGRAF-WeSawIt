import os
import bpy
import bmesh

# ==========================================================
# 1. BERSIHKAN SCENE LAMA
# ==========================================================
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# ==========================================================
# 2. PENGATURAN UKURAN (100% Sinkron dengan Lantai 1)
# ==========================================================
TEBAL_DINDING = 0.22
SETENGAH_T    = TEBAL_DINDING / 2.0
TEBAL_LANTAI  = 0.25
TINGGI_RUANG  = 2.85

# Batas luar area tengah Lt. 2 (sama persis dengan Lobi + Koridor Lt. 1)
LEBAR_TOTAL_X   = 12.0   # X = -6.0 .. +6.0 (menempel ke R. 201 & R. 202)
PANJANG_TOTAL_Y = 15.0   # Y = -7.5 .. +7.5 (menempel ke Kamar 204 & Tangga)

# Ukuran Koridor Bangsal Tengah & Lorong Samping
LEBAR_KORIDOR = 5.0      # X = -2.5 .. +2.5 (sejajar Koridor Lt. 1)
LEBAR_LORONG  = 4.0      # Y = -2.0 .. +2.0 (lorong ke R. 201 & R. 202)

# Ukuran Lubang Pintu (Pas 100% dengan pintu_bangsal.glb)
LEBAR_PINTU   = 1.25
TINGGI_PINTU  = 2.10

# Hitungan batas koordinat otomatis
LX = LEBAR_TOTAL_X / 2.0     # 6.0
LY = PANJANG_TOTAL_Y / 2.0   # 7.5
KX = LEBAR_KORIDOR / 2.0     # 2.5
RY = LEBAR_LORONG / 2.0      # 2.0

# ==========================================================
# 3. MATERIAL DASAR (Di Godot bisa di-override pakai tekstur)
# ==========================================================
def buat_material(nama, warna_rgba, roughness=0.8):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = warna_rgba
        bsdf.inputs["Roughness"].default_value = roughness
    return mat

mat_lantai  = buat_material("Mat_Lantai_Lt2",  (0.42, 0.44, 0.43, 1.0), roughness=0.55)
mat_dinding = buat_material("Mat_Dinding_Lt2", (0.72, 0.74, 0.70, 1.0), roughness=0.88)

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
# 5. BANGUN KORIDOR BANGSAL LT. 2 + LORONG KIRI & KANAN
# ==========================================================

# A. Pelat Lantai Lt. 2 (Menutup penuh area tengah -6..+6, -7.5..+7.5
#    sehingga otomatis jadi plafon rapat untuk Lobi & Koridor Lt. 1 di bawahnya!)
buat_balok(
    "Pelat_Lantai_Lt2",
    -LX - SETENGAH_T, LX + SETENGAH_T,
    -LY - SETENGAH_T, LY + SETENGAH_T,
    -TEBAL_LANTAI, 0.0,
    mat_lantai, bagian_lantai
)

# B. Dinding Ujung Selatan & Utara Koridor Bangsal Lt. 2
#    Selatan (Y = -7.5): Pintu menuju Kamar Pasien 204 (Spawn)
buat_dinding_x("Dinding_Lt2_Selatan", -KX - SETENGAH_T, KX + SETENGAH_T, y_tengah=-LY,
               pintu=(0.0, LEBAR_PINTU, TINGGI_PINTU))

#    Utara (Y = +7.5): Pintu menuju Tangga Penghubung Lt. 2 <-> Lt. 1
buat_dinding_x("Dinding_Lt2_Utara", -KX - SETENGAH_T, KX + SETENGAH_T, y_tengah=LY,
               pintu=(0.0, LEBAR_PINTU, TINGGI_PINTU))

# C. Dinding Samping Koridor Bangsal (terbuka di Y = -2..+2 untuk Lorong Kiri & Kanan)
buat_dinding_y("Dinding_Koridor_Kiri_Selatan",  -LY, -RY + SETENGAH_T, x_tengah=-KX)
buat_dinding_y("Dinding_Koridor_Kiri_Utara",     RY - SETENGAH_T,  LY, x_tengah=-KX)
buat_dinding_y("Dinding_Koridor_Kanan_Selatan", -LY, -RY + SETENGAH_T, x_tengah=KX)
buat_dinding_y("Dinding_Koridor_Kanan_Utara",    RY - SETENGAH_T,  LY, x_tengah=KX)

# D. Lorong Kiri (Menuju Ruang Perawat No. 201 di X = -6.0)
buat_dinding_x("Dinding_LorongKiri_Selatan", -LX - SETENGAH_T, -KX, y_tengah=-RY)
buat_dinding_x("Dinding_LorongKiri_Utara",   -LX - SETENGAH_T, -KX, y_tengah=RY)
buat_dinding_y("Dinding_Pintu_Perawat_201",  -RY, RY, x_tengah=-LX,
               pintu=(0.0, LEBAR_PINTU, TINGGI_PINTU))

# E. Lorong Kanan (Menuju Ruang Operasi No. 202 di X = +6.0)
buat_dinding_x("Dinding_LorongKanan_Selatan", KX, LX + SETENGAH_T, y_tengah=-RY)
buat_dinding_x("Dinding_LorongKanan_Utara",   KX, LX + SETENGAH_T, y_tengah=RY)
buat_dinding_y("Dinding_Pintu_Operasi_202",  -RY, RY, x_tengah=LX,
               pintu=(0.0, LEBAR_PINTU, TINGGI_PINTU))

# F. Gabungkan jadi 2 objek bersih: Lantai_Lt2-col & Dinding_Lt2-col
lantai_obj  = gabung_objek(bagian_lantai,  "Lantai_Lt2-col",  skala_uv=0.5)
dinding_obj = gabung_objek(bagian_dinding, "Dinding_Lt2-col", skala_uv=0.5)

# ==========================================================
# 6. OTOMATIS EKSPOR KE .GLB UNTUK GODOT
# ==========================================================
output_glb = r"D:\SEMESTER 3 JTK\KOMGRAF\Praktek\GODOT 3D\Game-3D-KOMGRAF-WeSawIt\Asset\python\sahizidan\gedung_rs_lt2.glb"
os.makedirs(os.path.dirname(output_glb), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=output_glb,
    export_format='GLB',
    export_yup=True,
)
print("Koridor Bangsal & Lorong Lantai 2 berhasil diekspor ke:", output_glb)