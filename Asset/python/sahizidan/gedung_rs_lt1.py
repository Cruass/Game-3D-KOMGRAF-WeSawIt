import bpy

# ==========================================================
# 1. BERSIHKAN SCENE LAMA
# ==========================================================
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# ==========================================================
# 2. PENGATURAN UKURAN (Ubah angka di sini untuk atur lebar!)
# ==========================================================
TEBAL_DINDING = 0.28
SETENGAH_T    = TEBAL_DINDING / 2.0
TEBAL_LANTAI  = 0.25
TINGGI_RUANG  = 3.60

# Ukuran Lobi Utama & IGD
LEBAR_LOBI    = 12.0   # Total lebar kiri-kanan (X = -6 .. +6)
PANJANG_LOBI  = 7.5    # Kedalaman depan-belakang (Y = -7.5 .. 0)

# Ukuran Koridor Lantai 1
LEBAR_KORIDOR   = 5.0  # Total lebar koridor (X = -2.5 .. +2.5)
PANJANG_KORIDOR = 7.5  # Panjang koridor (Y = 0 .. +7.5)

# Ukuran Lubang Pintu
LEBAR_PINTU   = 1.60
TINGGI_PINTU  = 2.40
LEBAR_KELUAR  = 2.60   # Pintu keluar ganda RS
TINGGI_KELUAR = 2.60

# Hitungan batas koordinat otomatis
LX = LEBAR_LOBI / 2.0
LY = PANJANG_LOBI
KX = LEBAR_KORIDOR / 2.0
KY = PANJANG_KORIDOR

# ==========================================================
# 3. MATERIAL SEDERHANA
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
mat_dinding = buat_material("Mat_Dinding_RS", (0.72, 0.74, 0.70, 1.0), roughness=0.88)

# ==========================================================
# 4. FUNGSI PEMBANTU (BALOK & DINDING BERPINTU)
# ==========================================================
def buat_balok(nama, x1, x2, y1, y2, z1, z2, material=None):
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
    return obj


def buat_dinding_x(nama, x1, x2, y_tengah, pintu=None):
    y1 = y_tengah - SETENGAH_T
    y2 = y_tengah + SETENGAH_T

    if pintu is None:
        buat_balok(f"{nama}-col", x1, x2, y1, y2, 0.0, TINGGI_RUANG, mat_dinding)
        return

    px, pw, ph = pintu
    p_kiri  = px - pw / 2.0
    p_kanan = px + pw / 2.0

    buat_balok(f"{nama}_Kiri-col",  x1, p_kiri,  y1, y2, 0.0, TINGGI_RUANG, mat_dinding)
    buat_balok(f"{nama}_Kanan-col", p_kanan, x2, y1, y2, 0.0, TINGGI_RUANG, mat_dinding)
    buat_balok(f"{nama}_Atas-col",  p_kiri, p_kanan, y1, y2, ph, TINGGI_RUANG, mat_dinding)


def buat_dinding_y(nama, y1, y2, x_tengah, pintu=None):
    x1 = x_tengah - SETENGAH_T
    x2 = x_tengah + SETENGAH_T

    if pintu is None:
        buat_balok(f"{nama}-col", x1, x2, y1, y2, 0.0, TINGGI_RUANG, mat_dinding)
        return

    py, pw, ph = pintu
    p_bawah = py - pw / 2.0
    p_atas  = py + pw / 2.0

    buat_balok(f"{nama}_Bawah-col", x1, x2, y1, p_bawah, 0.0, TINGGI_RUANG, mat_dinding)
    buat_balok(f"{nama}_AtasY-col", x1, x2, p_atas, y2,  0.0, TINGGI_RUANG, mat_dinding)
    buat_balok(f"{nama}_Atas-col",  x1, x2, p_bawah, p_atas, ph, TINGGI_RUANG, mat_dinding)


# ==========================================================
# 5. BANGUN BAGIAN INTI LANTAI 1 (LOBI IGD + KORIDOR LT. 1)
# ==========================================================

# A. Lantai (permukaan injak di Z = 0.0)
buat_balok("Lantai_Lobi_IGD-col",    -LX - SETENGAH_T, LX + SETENGAH_T, -LY - SETENGAH_T, 0.0, -TEBAL_LANTAI, 0.0, mat_lantai)
buat_balok("Lantai_Koridor_Lt1-col", -KX - SETENGAH_T, KX + SETENGAH_T, 0.0, KY + SETENGAH_T,  -TEBAL_LANTAI, 0.0, mat_lantai)

# B. Dinding Lobi Utama & IGD
#    Selatan (Pintu Keluar Utama di tengah X = 0)
buat_dinding_x("Dinding_Lobi_Selatan", -LX - SETENGAH_T, LX + SETENGAH_T, y_tengah=-LY,
               pintu=(0.0, LEBAR_KELUAR, TINGGI_KELUAR))

#    Kiri (Pintu menuju Ruang Farmasi No. 101)
posisi_pintu_samping = -LY * 0.45
buat_dinding_y("Dinding_Lobi_Kiri", -LY, SETENGAH_T, x_tengah=-LX,
               pintu=(posisi_pintu_samping, LEBAR_PINTU, TINGGI_PINTU))

#    Kanan (Pintu menuju Rekam Medis No. 102)
buat_dinding_y("Dinding_Lobi_Kanan", -LY, SETENGAH_T, x_tengah=LX,
               pintu=(posisi_pintu_samping, LEBAR_PINTU, TINGGI_PINTU))

#    Sekat transisi Lobi ke Koridor (menyisakan bukaan selebar LEBAR_KORIDOR)
buat_dinding_x("Dinding_Sekat_Lobi_Kiri",  -LX, -KX + SETENGAH_T, y_tengah=0.0)
buat_dinding_x("Dinding_Sekat_Lobi_Kanan",  KX - SETENGAH_T,  LX, y_tengah=0.0)

# C. Dinding Koridor Lantai 1
buat_dinding_y("Dinding_Koridor_Kiri",  0.0, KY, x_tengah=-KX)
buat_dinding_y("Dinding_Koridor_Kanan", 0.0, KY, x_tengah=KX)

#    Utara Koridor (Pintu menuju Ruang Tangga di X = 0)
buat_dinding_x("Dinding_Koridor_Utara", -KX - SETENGAH_T, KX + SETENGAH_T, y_tengah=KY,
               pintu=(0.0, LEBAR_PINTU, TINGGI_PINTU))

print(f"Lobi ({LEBAR_LOBI}x{PANJANG_LOBI}m) & Koridor ({LEBAR_KORIDOR}x{PANJANG_KORIDOR}m) berhasil dibuat!")