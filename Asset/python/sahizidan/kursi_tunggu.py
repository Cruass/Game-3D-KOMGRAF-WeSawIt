import os
import math
import bpy

# ==========================================================
# 1. BERSIHKAN SCENE LAMA
# ==========================================================
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# ==========================================================
# 2. PENGATURAN UKURAN KURSI TUNGGU BESI (3 Dudukan, Satuan: Meter)
#    Menghadap depan = arah -Y (di Godot = +Z)
#    Punggung / sandaran = arah +Y (di Godot = -Z)
# ==========================================================
JUMLAH_KURSI   = 3
LEBAR_DUDUKAN  = 0.50
JARAK_ANTAR    = 0.58   # Jarak pusat antar kursi
TINGGI_DUDUK   = 0.44   # Tinggi permukaan dudukan dari lantai
SUDUT_SANDARAN = -12.0  # Miring ke belakang (+Y) 12 derajat

TOTAL_LEBAR    = (JUMLAH_KURSI - 1) * JARAK_ANTAR + LEBAR_DUDUKAN + 0.14  # ~1.80 m

# ==========================================================
# 3. MATERIAL TEMA RUMAH SAKIT TUA (Kontras dari dinding)
# ==========================================================
def buat_material(nama, rgba, roughness=0.6, metallic=0.0):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat

mat_rangka  = buat_material("Mat_Kursi_BesiHitam", (0.11, 0.12, 0.13, 1.0), roughness=0.45, metallic=0.82)
mat_dudukan = buat_material("Mat_Kursi_BiruRS",    (0.14, 0.27, 0.31, 1.0), roughness=0.55, metallic=0.25)
mat_logam   = buat_material("Mat_Kursi_Chrome",    (0.50, 0.52, 0.52, 1.0), roughness=0.35, metallic=0.88)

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


def buat_balok_miring(nama, lokasi, ukuran, rotasi_deg, material):
    rot_rad = tuple(math.radians(a) for a in rotasi_deg)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=lokasi, rotation=rot_rad)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = ukuran
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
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
# 5. BANGUN KURSI TUNGGU BESI RUMAH SAKIT
# ==========================================================
bagian = []
hx = TOTAL_LEBAR / 2.0  # ~0.90 m

# A. Palang rangka utama horizontal di bawah seluruh dudukan
bagian.append(buat_balok("Palang_Utama", -hx + 0.04, hx - 0.04, -0.04, 0.04, 0.34, 0.40, mat_rangka))

# B. Rangka kaki besi sejajar (kiri & kanan) + sandaran tangan (armrest)
for sisi, label in [(-1, "Kiri"), (1, "Kanan")]:
    kx = sisi * (hx - 0.14)  # Posisi kaki kiri (-0.76) dan kanan (+0.76)
    ax = sisi * (hx - 0.03)  # Posisi sandaran tangan di ujung paling luar

    # Tapak kaki sejajar lantai (-Y ke +Y) + 2 bantalan karet ujung
    bagian.append(buat_balok(f"Tapak_Kaki_{label}", kx - 0.025, kx + 0.025, -0.27, 0.29, 0.02, 0.055, mat_rangka))
    bagian.append(buat_balok(f"Karet_Depan_{label}",    kx - 0.03, kx + 0.03, -0.28, -0.22, 0.0, 0.025, mat_rangka))
    bagian.append(buat_balok(f"Karet_Belakang_{label}", kx - 0.03, kx + 0.03,  0.24,  0.30, 0.0, 0.025, mat_rangka))

    # Tiang kaki vertikal depan & belakang menyambung ke palang utama
    bagian.append(buat_balok(f"Tiang_Kaki_{label}", kx - 0.025, kx + 0.025, -0.04, 0.04, 0.055, 0.34, mat_rangka))

    # Sandaran tangan (armrest) logam di ujung kiri & kanan bangku
    bagian.append(buat_balok(f"Tiang_Arm_Depan_{label}",    ax - 0.018, ax + 0.018, -0.21, -0.17, 0.37, 0.62, mat_logam))
    bagian.append(buat_balok(f"Tiang_Arm_Belakang_{label}", ax - 0.018, ax + 0.018,  0.15,  0.19, 0.37, 0.62, mat_logam))
    bagian.append(buat_balok(f"Pegangan_Arm_{label}",       ax - 0.025, ax + 0.025, -0.23,  0.21, 0.61, 0.645, mat_logam))
    bagian.append(buat_balok(f"Sambung_Arm_{label}",        min(kx, ax), max(kx, ax), -0.02, 0.02, 0.35, 0.39, mat_rangka))

# C. Loop 3 Dudukan Datar + Sandaran Balok Miring
awal_x = -((JUMLAH_KURSI - 1) * JARAK_ANTAR) / 2.0
for i in range(JUMLAH_KURSI):
    cx = awal_x + i * JARAK_ANTAR
    hw = LEBAR_DUDUKAN / 2.0

    # 1) Dudukan datar
    bagian.append(buat_balok(
        f"Dudukan_{i+1}",
        cx - hw, cx + hw,
        -0.24, 0.20,
        TINGGI_DUDUK - 0.04, TINGGI_DUDUK,
        mat_dudukan
    ))

    # 2) Dua batang penyangga besi miring menghubungkan palang ke sandaran
    for sx_off in (-0.14, 0.14):
        bagian.append(buat_balok_miring(
            f"Penyangga_Sandaran_{i+1}",
            lokasi=(cx + sx_off, 0.215, 0.56),
            ukuran=(0.03, 0.025, 0.32),
            rotasi_deg=(SUDUT_SANDARAN, 0.0, 0.0),
            material=mat_rangka
        ))

    # 3) Sandaran balok miring ke belakang (-12 derajat)
    bagian.append(buat_balok_miring(
        f"Sandaran_{i+1}",
        lokasi=(cx, 0.225, 0.67),
        ukuran=(LEBAR_DUDUKAN, 0.045, 0.38),
        rotasi_deg=(SUDUT_SANDARAN, 0.0, 0.0),
        material=mat_dudukan
    ))

kursi_obj = gabung_objek(bagian, "Kursi_Tunggu-col")

# ==========================================================
# 6. OTOMATIS EKSPOR KE .GLB UNTUK GODOT
# ==========================================================
output_glb = r"D:\SEMESTER 3 JTK\KOMGRAF\Praktek\GODOT 3D\Game-3D-KOMGRAF-WeSawIt\Asset\python\sahizidan\kursi_tunggu.glb"
os.makedirs(os.path.dirname(output_glb), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=output_glb,
    export_format='GLB',
    export_yup=True,
)
print("C-05 Kursi Tunggu Besi berhasil dibuat & diekspor ke:", output_glb)