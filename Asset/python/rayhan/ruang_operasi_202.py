import os
import bpy
import bmesh

# ==========================================================
# 1. BERSIHKAN SCENE LAMA
# ==========================================================
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# ==========================================================
# 2. PENGATURAN UKURAN (100% sinkron dengan gedung_rs_lt2.py & ruang_rekam_medis_102.py)
# ==========================================================
TEBAL_DINDING = 0.22
SETENGAH_T    = TEBAL_DINDING / 2.0  # 0.11 m
TEBAL_LANTAI  = 0.25
TINGGI_RUANG  = 2.85

# Batas koordinat Ruang Operasi No. 202 (Sayap Kanan Lantai 2, tepat di atas Rekam Medis 102)
X_KIRI    = 6.0     # Menempel tepat di sisi kanan Lorong '+' Lobi Lt. 2
X_KANAN   = 13.5
Y_SELATAN = -7.5
Y_UTARA   = 7.5

# Setengah lebar lorong horizontal '+' Lobi Lt. 2 (Y = -2.0 .. +2.0 sudah ada Pintu_Operasi_202)
RY = 2.0

# ==========================================================
# 3. MATERIAL DASAR (Di Godot di-override pakai tekstur)
# ==========================================================
def buat_material(nama, warna_rgba, roughness=0.8):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = warna_rgba
        bsdf.inputs["Roughness"].default_value = roughness
    return mat

mat_lantai  = buat_material("Mat_Lantai_Operasi202",  (0.42, 0.44, 0.43, 1.0), roughness=0.55)
mat_dinding = buat_material("Mat_Dinding_Operasi202", (0.72, 0.74, 0.70, 1.0), roughness=0.88)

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


def terapkan_uv_kotak(obj, skala=0.5):
    """UV kotak proporsional agar tekstur eksternal di Godot tidak melar."""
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
    # Origin tetap di (0, 0, 0) supaya di Godot langsung pas nempel ke Lobi Lt. 2!
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    terapkan_uv_kotak(hasil, skala=skala_uv)
    return hasil


# ==========================================================
# 5. BANGUN RUANG OPERASI NO. 202 (SAYAP KANAN LT. 2)
# ==========================================================

# A. Pelat Lantai (Mulai tepat di X = +6.11 agar tidak tumpang tindih dengan Pelat_Lantai_Lt2,
#    sekaligus menjadi plafon rapat untuk Ruang Rekam Medis 102 di bawahnya)
buat_balok(
    "Lantai_202",
    X_KIRI + SETENGAH_T,     # +6.11
    X_KANAN + SETENGAH_T,    # +13.61
    Y_SELATAN - SETENGAH_T,  # -7.61
    Y_UTARA + SETENGAH_T,    # +7.61
    -TEBAL_LANTAI, 0.0,
    mat_lantai, bagian_lantai
)

# B. Dinding Ruang Operasi 202
#    1) Dinding Timur / Kanan Luar (X = +13.5, full Selatan ke Utara)
buat_balok(
    "Dinding_202_Timur",
    X_KANAN - SETENGAH_T, X_KANAN + SETENGAH_T,
    Y_SELATAN - SETENGAH_T, Y_UTARA + SETENGAH_T,
    0.0, TINGGI_RUANG, mat_dinding, bagian_dinding
)

#    2) Dinding Selatan / Depan (Y = -7.5)
buat_balok(
    "Dinding_202_Selatan",
    X_KIRI - SETENGAH_T, X_KANAN - SETENGAH_T,
    Y_SELATAN - SETENGAH_T, Y_SELATAN + SETENGAH_T,
    0.0, TINGGI_RUANG, mat_dinding, bagian_dinding
)

#    3) Dinding Utara / Belakang (Y = +7.5)
buat_balok(
    "Dinding_202_Utara",
    X_KIRI - SETENGAH_T, X_KANAN - SETENGAH_T,
    Y_UTARA - SETENGAH_T, Y_UTARA + SETENGAH_T,
    0.0, TINGGI_RUANG, mat_dinding, bagian_dinding
)

#    4) Dinding Barat (X = +6.0): HANYA dibuat di luar rentang lorong Y = -2.0 .. +2.0
#       karena di Y = -2.0 .. +2.0 sudah ada Dinding_Pintu_Operasi_202 dari gedung_rs_lt2.glb!
buat_balok(
    "Dinding_202_Barat_Selatan",
    X_KIRI - SETENGAH_T, X_KIRI + SETENGAH_T,
    Y_SELATAN + SETENGAH_T, -RY - SETENGAH_T,
    0.0, TINGGI_RUANG, mat_dinding, bagian_dinding
)
buat_balok(
    "Dinding_202_Barat_Utara",
    X_KIRI - SETENGAH_T, X_KIRI + SETENGAH_T,
    RY + SETENGAH_T, Y_UTARA - SETENGAH_T,
    0.0, TINGGI_RUANG, mat_dinding, bagian_dinding
)

# C. Gabung jadi 2 objek bersih dengan collision otomatis (-col)
lantai_obj  = gabung_objek(bagian_lantai,  "Lantai_Operasi202-col",  skala_uv=0.5)
dinding_obj = gabung_objek(bagian_dinding, "Dinding_Operasi202-col", skala_uv=0.5)

# ==========================================================
# 6. OTOMATIS EKSPOR KE .GLB UNTUK GODOT
# ==========================================================
script_dir = os.path.dirname(os.path.abspath(__file__))
output_glb = os.path.join(script_dir, "ruang_operasi_202.glb")
os.makedirs(os.path.dirname(output_glb), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=output_glb,
    export_format='GLB',
    export_yup=True,
)
print("Ruang Operasi (No. 202) berhasil dibuat & diekspor ke:", output_glb)

