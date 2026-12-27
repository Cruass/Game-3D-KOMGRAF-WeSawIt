import os
import bpy
import bmesh

# ==========================================================
# 1. BERSIHKAN SCENE LAMA
# ==========================================================
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# ==========================================================
# 2. PENGATURAN UKURAN (100% sinkron dengan gedung_rs_lt1.py)
# ==========================================================
TEBAL_DINDING = 0.22
SETENGAH_T    = TEBAL_DINDING / 2.0
TEBAL_LANTAI  = 0.25
TINGGI_RUANG  = 2.85

# Batas koordinat Ruang Rekam Medis No. 102 (Sayap Kanan Lantai 1)
X_KIRI    = 6.0    # Tepat menempel sisi kanan Lobi Utama
LEBAR_X   = 7.5    # Lebar ruangan ke kanan (6.0 .. 13.5)
X_KANAN   = X_KIRI + LEBAR_X

Y_SELATAN = -7.5   # Segaris dengan dinding depan Lobi
Y_UTARA   = 7.5    # Segaris dengan ujung utara Koridor Lt. 1

# ==========================================================
# 3. MATERIAL DASAR (Nanti di Godot bisa di-override pakai tekstur)
# ==========================================================
def buat_material(nama, warna_rgba, roughness=0.8):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = warna_rgba
        bsdf.inputs["Roughness"].default_value = roughness
    return mat

mat_lantai  = buat_material("Mat_Lantai_RekamMedis",  (0.36, 0.40, 0.38, 1.0), roughness=0.65)
mat_dinding = buat_material("Mat_Dinding_RekamMedis", (0.72, 0.74, 0.70, 1.0), roughness=0.88)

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
    # Origin tetap di (0, 0, 0) supaya di Godot langsung pas nempel ke Lobi!
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    terapkan_uv_kotak(hasil, skala=skala_uv)
    return hasil


# ==========================================================
# 5. BANGUN RUANG REKAM MEDIS NO. 102 (SAYAP KANAN LT. 1)
# ==========================================================

# A. Lantai (Mulai tepat di X_KIRI + SETENGAH_T agar tidak tumpang tindih dengan Lobi)
buat_balok(
    "Lantai_102",
    X_KIRI + SETENGAH_T, X_KANAN + SETENGAH_T,
    Y_SELATAN - SETENGAH_T, Y_UTARA + SETENGAH_T,
    -TEBAL_LANTAI, 0.0,
    mat_lantai, bagian_lantai
)

# B. Dinding Luar Ruangan 102
#    1) Dinding Selatan (Y = -7.5, menyambung rata dari tembok depan Lobi)
buat_balok(
    "Dinding_102_Selatan",
    X_KIRI + SETENGAH_T, X_KANAN + SETENGAH_T,
    Y_SELATAN - SETENGAH_T, Y_SELATAN + SETENGAH_T,
    0.0, TINGGI_RUANG, mat_dinding, bagian_dinding
)

#    2) Dinding Timur / Kanan Luar (X = +13.5)
buat_balok(
    "Dinding_102_Timur",
    X_KANAN - SETENGAH_T, X_KANAN + SETENGAH_T,
    Y_SELATAN + SETENGAH_T, Y_UTARA - SETENGAH_T,
    0.0, TINGGI_RUANG, mat_dinding, bagian_dinding
)

#    3) Dinding Utara (Y = +7.5, segaris dengan ujung Koridor Lt. 1)
buat_balok(
    "Dinding_102_Utara",
    X_KIRI - SETENGAH_T, X_KANAN + SETENGAH_T,
    Y_UTARA - SETENGAH_T, Y_UTARA + SETENGAH_T,
    0.0, TINGGI_RUANG, mat_dinding, bagian_dinding
)

#    4) Dinding Barat-Utara (X = +6.0, HANYA dari Y = 0 sampai Y = +7.5)
#       Bagian Y = -7.5 .. 0 TIDAK dibuat karena sudah ada dinding kanan Lobi + Pintu 102!
buat_balok(
    "Dinding_102_BaratUtara",
    X_KIRI - SETENGAH_T, X_KIRI + SETENGAH_T,
    SETENGAH_T, Y_UTARA - SETENGAH_T,
    0.0, TINGGI_RUANG, mat_dinding, bagian_dinding
)

# C. Gabung jadi 2 objek bersih: Lantai_RekamMedis-col & Dinding_RekamMedis-col
lantai_obj  = gabung_objek(bagian_lantai,  "Lantai_RekamMedis-col",  skala_uv=0.5)
dinding_obj = gabung_objek(bagian_dinding, "Dinding_RekamMedis-col", skala_uv=0.5)

# ==========================================================
# 6. OTOMATIS EKSPOR KE .GLB UNTUK GODOT
# ==========================================================
output_glb = r"D:\SEMESTER 3 JTK\KOMGRAF\Praktek\GODOT 3D\Game-3D-KOMGRAF-WeSawIt\Asset\python\sahizidan\ruang_rekam_medis_102.glb"
os.makedirs(os.path.dirname(output_glb), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=output_glb,
    export_format='GLB',
    export_yup=True,
)
print("Ruang Rekam Medis (No. 102) berhasil dibuat & diekspor ke:", output_glb)