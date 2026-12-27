import os
import bpy
import bmesh

# ==========================================================
# 1. BERSIHKAN SCENE LAMA
# ==========================================================
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# ==========================================================
# 2. PENGATURAN UKURAN GLOBAL (Sesuai Patokan Denah RS Sunyi)
# ==========================================================
TEBAL_DINDING = 0.22
SETENGAH_T    = TEBAL_DINDING / 2.0  # 0.11 m
TEBAL_LANTAI  = 0.25
TINGGI_RUANG  = 2.85

# Batas Koordinat Ruang Kiri · Farmasi (101)
X_KIRI    = -13.5
X_KANAN   = -6.0
Y_SELATAN = -7.5
Y_UTARA   = 7.5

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

mat_lantai  = buat_material("Mat_Lantai_Farmasi",  (0.42, 0.44, 0.43, 1.0), roughness=0.55)
mat_dinding = buat_material("Mat_Dinding_Farmasi", (0.72, 0.74, 0.70, 1.0), roughness=0.88)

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


def buat_dinding_x(nama, x1, x2, y_tengah):
    y1 = y_tengah - SETENGAH_T
    y2 = y_tengah + SETENGAH_T
    buat_balok(nama, x1, x2, y1, y2, 0.0, TINGGI_RUANG, mat_dinding, bagian_dinding)


def buat_dinding_y(nama, y1, y2, x_tengah):
    x1 = x_tengah - SETENGAH_T
    x2 = x_tengah + SETENGAH_T
    buat_balok(nama, x1, x2, y1, y2, 0.0, TINGGI_RUANG, mat_dinding, bagian_dinding)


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
# 5. BANGUN LANTAI & DINDING RUANG KIRI · FARMASI (101)
# ==========================================================

# A. Lantai Farmasi (berakhir tepat di X = -6.11 agar tidak tumpang tindih dengan Lobi)
buat_balok(
    "Lantai_Farmasi_101",
    X_KIRI - SETENGAH_T,       # -13.61
    X_KANAN - SETENGAH_T,      # -6.11
    Y_SELATAN - SETENGAH_T,    # -7.61
    Y_UTARA + SETENGAH_T,      # +7.61
    -TEBAL_LANTAI,             # -0.25
    0.0,
    mat_lantai,
    bagian_lantai,
)

# B. Dinding Farmasi
# 1) Dinding Barat / Kiri (full dari Selatan ke Utara)
buat_dinding_y("Dinding_Farmasi_Barat", Y_SELATAN - SETENGAH_T, Y_UTARA + SETENGAH_T, x_tengah=X_KIRI)

# 2) Dinding Selatan / Bawah (berhenti di X = -6.11 agar tidak dobel dengan sudut Lobi)
buat_dinding_x("Dinding_Farmasi_Selatan", X_KIRI - SETENGAH_T, X_KANAN - SETENGAH_T, y_tengah=Y_SELATAN)

# 3) Dinding Utara / Atas (full sampai sudut kanan-atas)
buat_dinding_x("Dinding_Farmasi_Utara", X_KIRI - SETENGAH_T, X_KANAN + SETENGAH_T, y_tengah=Y_UTARA)

# 4) Dinding Timur-Atas / Kanan-Atas (mulai dari Y = +0.11 sampai Utara;
#    bagian Y = -7.5..0.0 TIDAK dibuat karena sudah memakai Dinding_Lobi_Kiri)
buat_dinding_y("Dinding_Farmasi_Timur_Atas", SETENGAH_T, Y_UTARA + SETENGAH_T, x_tengah=X_KANAN)

# C. Gabungkan menjadi 2 objek bersih dengan origin (0, 0, 0) & UV kotak skala 0.5
lantai_obj  = gabung_objek(bagian_lantai,  "Lantai_Farmasi_101-col",  skala_uv=0.5)
dinding_obj = gabung_objek(bagian_dinding, "Dinding_Farmasi_101-col", skala_uv=0.5)

# ==========================================================
# 6. OTOMATIS EKSPOR KE .GLB UNTUK GODOT
# ==========================================================
output_glb = r"c:\Kuliah\Matkul Semester 3\Komgraf\Praktek Pak Rizky\Tubes Godot\Game-3D-KOMGRAF-WeSawIt\Asset\python\irfan\ruang_farmasi_101.glb"
os.makedirs(os.path.dirname(output_glb), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=output_glb,
    export_format='GLB',
    export_yup=True,
)
print("ruang_farmasi_101.glb berhasil diekspor (Lantai_Farmasi_101-col & Dinding_Farmasi_101-col)!")
