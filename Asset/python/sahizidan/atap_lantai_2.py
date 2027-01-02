import os
import bpy
import bmesh

# ==========================================================
# 1. BERSIHKAN SCENE LAMA
# ==========================================================
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# ==========================================================
# 2. PENGATURAN UKURAN (100% sinkron dengan semua ruang Lt. 2)
# ==========================================================
TEBAL_DINDING = 0.22
SETENGAH_T    = TEBAL_DINDING / 2.0  # 0.11 m
TINGGI_RUANG  = 2.85                 # Permukaan plafon dalam (tempat lampu nempel)
TEBAL_PLAFON  = 0.20                 # Pelat beton plafon (Z = 2.85 .. 3.05)
TRITISAN      = 0.45                 # Overhang atap luar khas gedung RS

# ==========================================================
# 3. MATERIAL KONTRAS RUMAH SAKIT TUA
# ==========================================================
def buat_material(nama, rgba, roughness=0.82, metallic=0.0):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat

mat_plafon = buat_material("Mat_Plafon_DalamRS", (0.44, 0.46, 0.44, 1.0), roughness=0.88)
mat_balok  = buat_material("Mat_Balok_PlafonRS", (0.30, 0.33, 0.32, 1.0), roughness=0.85)
mat_lis    = buat_material("Mat_Lis_BetonAtap",  (0.54, 0.56, 0.52, 1.0), roughness=0.82)
mat_genteng= buat_material("Mat_Genteng_RS",     (0.16, 0.22, 0.23, 1.0), roughness=0.72)
mat_nok    = buat_material("Mat_Nok_AtapRS",     (0.11, 0.14, 0.15, 1.0), roughness=0.65)

# ==========================================================
# 4. FUNGSI PEMBANTU GEOMETRI (BALOK & ATAP LIMAS MIRING)
# ==========================================================
bagian_atap = []

def buat_balok(nama, x1, x2, y1, y2, z1, z2, material):
    cx = (x1 + x2) / 2.0
    cy = (y1 + y2) / 2.0
    cz = (z1 + z2) / 2.0
    sx, sy, sz = abs(x2 - x1), abs(y2 - y1), abs(z2 - z1)
    if sx < 0.001 or sy < 0.001 or sz < 0.001:
        return None
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    bagian_atap.append(obj)
    return obj


def buat_limas(nama, x1, x2, y1, y2, z_bawah, rx1, rx2, ry1, ry2, z_puncak, material):
    """Membuat bentuk atap limas/pelana miring yang rapat dan normalnya rapi."""
    mesh = bpy.data.meshes.new(nama)
    obj = bpy.data.objects.new(nama, mesh)
    bpy.context.collection.objects.link(obj)

    bm = bmesh.new()
    b0 = bm.verts.new((x1, y1, z_bawah))
    b1 = bm.verts.new((x2, y1, z_bawah))
    b2 = bm.verts.new((x2, y2, z_bawah))
    b3 = bm.verts.new((x1, y2, z_bawah))

    t0 = bm.verts.new((rx1, ry1, z_puncak))
    t1 = bm.verts.new((rx2, ry1, z_puncak))
    t2 = bm.verts.new((rx2, ry2, z_puncak))
    t3 = bm.verts.new((rx1, ry2, z_puncak))

    bm.faces.new((b3, b2, b1, b0))  # Bawah
    bm.faces.new((t0, t1, t2, t3))  # Puncak
    bm.faces.new((b0, b1, t1, t0))  # Lereng Selatan
    bm.faces.new((b1, b2, t2, t1))  # Lereng Timur
    bm.faces.new((b2, b3, t3, t2))  # Lereng Utara
    bm.faces.new((b3, b0, t0, t3))  # Lereng Barat

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj.data.materials.append(material)
    bagian_atap.append(obj)
    return obj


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


# ==========================================================
# 5. BAGIAN A: PELAT PLAFON DALAM (Rapat, Z = 2.85 .. 3.05)
# ==========================================================
z_plafon = TINGGI_RUANG
z_dak    = TINGGI_RUANG + TEBAL_PLAFON  # 3.05

# Pelat utama (R. Perawat 201 + Lobi Lt. 2 + R. Operasi 202)
buat_balok("Plafon_Utama", -13.5 - SETENGAH_T, 13.5 + SETENGAH_T,
           -7.5 - SETENGAH_T, 7.5 + SETENGAH_T, z_plafon, z_dak, mat_plafon)

# Pelat Kamar Pasien 204 (Selatan)
buat_balok("Plafon_Kamar204", -2.5 - SETENGAH_T, 2.5 + SETENGAH_T,
           -13.5 - SETENGAH_T, -7.5 - SETENGAH_T, z_plafon, z_dak, mat_plafon)

# ==========================================================
# 6. BAGIAN B: LEKUKAN BALOK & LIS PLAFON DALAM (Khas RS)
#    Turun 10 cm (Z = 2.75 .. 2.85), aman dari lampu di Y = 2.85!
# ==========================================================
z_balok_bawah = z_plafon - 0.10  # 2.75 m
lebar_balok   = 0.18
hb            = lebar_balok / 2.0

# 1) Balok melintang sepanjang Koridor Lobi Lt. 2 (X = -2.39 .. +2.39)
for py in (-6.0, -2.5, 2.5, 6.0):
    buat_balok(f"Balok_Koridor_{py}", -2.39, 2.39, py - hb, py + hb, z_balok_bawah, z_plafon, mat_balok)

#    Lis tepi kiri & kanan sepanjang Koridor Lobi Lt. 2
buat_balok("Lis_Koridor_Kiri",  -2.39, -2.23, -7.39, 7.39, z_plafon - 0.07, z_plafon, mat_balok)
buat_balok("Lis_Koridor_Kanan",  2.23,  2.39, -7.39, 7.39, z_plafon - 0.07, z_plafon, mat_balok)

# 2) Balok melintang di Lorong Kiri & Lorong Kanan (X = -5.89..-2.5 & +2.5..+5.89)
for px in (-4.2, 4.2):
    buat_balok(f"Balok_Lorong_{px}", px - hb, px + hb, -1.89, 1.89, z_balok_bawah, z_plafon, mat_balok)

# 3) Balok melintang di Kamar Pasien 204 (Y = -9.0 & -12.0 -> tengah -10.5 lega buat lampu!)
for py in (-9.0, -12.0):
    buat_balok(f"Balok_204_{py}", -2.39, 2.39, py - hb, py + hb, z_balok_bawah, z_plafon, mat_balok)

# 4) Balok melintang di Ruang Perawat 201 (Kiri) & Ruang Operasi 202 (Kanan)
for py in (-5.0, -1.5, 1.5, 5.0):
    buat_balok(f"Balok_201_{py}", -13.39, -6.11, py - hb, py + hb, z_balok_bawah, z_plafon, mat_balok)
    buat_balok(f"Balok_202_{py}",   6.11, 13.39, py - hb, py + hb, z_balok_bawah, z_plafon, mat_balok)

# ==========================================================
# 7. BAGIAN C: LIS TRITISAN BERTINGKAT (2 TRAP LUAR)
# ==========================================================
# Trap 1 (menjorok 22 cm)
t1 = 0.22
buat_balok("Lis_Trap1_Utama", -13.61 - t1, 13.61 + t1, -7.61 - t1, 7.61 + t1, 2.88, 3.02, mat_lis)
buat_balok("Lis_Trap1_204",    -2.61 - t1,  2.61 + t1, -13.61 - t1, -7.61 - t1, 2.88, 3.02, mat_lis)

# Trap 2 (menjorok 45 cm, jadi bibir atap RS)
t2 = TRITISAN
buat_balok("Lis_Trap2_Utama", -13.61 - t2, 13.61 + t2, -7.61 - t2, 7.61 + t2, 3.02, 3.18, mat_lis)
buat_balok("Lis_Trap2_204",    -2.61 - t2,  2.61 + t2, -13.61 - t2, -7.61 - t2, 3.02, 3.18, mat_lis)

# ==========================================================
# 8. BAGIAN D: ATAP LIMAS MIRING BERBENTUK T + NOK PUNCAK
# ==========================================================
z_mulai_atap = 3.18

# Atap Limas Utama (membentang di atas 201 + Lobi Lt. 2 + 202, puncak Z = 5.58 m)
buat_limas(
    "Atap_Limas_Utama",
    -13.61 - t2, 13.61 + t2,
    -7.61 - t2,   7.61 + t2,
    z_mulai_atap,
    -9.5, 9.5,
    -0.08, 0.08,
    5.58,
    mat_genteng
)

# Atap Limas Sayap Selatan (Kamar Pasien 204, menyatu mulus ke lereng atap utama)
buat_limas(
    "Atap_Limas_Selatan",
    -2.61 - t2,  2.61 + t2,
    -13.61 - t2, -2.0,
    z_mulai_atap,
    -0.08, 0.08,
    -12.0, -2.0,
    4.78,
    mat_genteng
)

# Nok / Bubungan Puncak Atap (mempertegas lekukan garis puncak atap RS)
buat_balok("Nok_Utama",   -9.65, 9.65, -0.14, 0.14, 5.54, 5.70, mat_nok)
buat_balok("Nok_Selatan", -0.14, 0.14, -12.15, -2.6, 4.74, 4.88, mat_nok)

# ==========================================================
# 9. GABUNG JADI 1 OBJEK + COLLISION (-col) & EKSPOR .GLB
# ==========================================================
bpy.ops.object.select_all(action='DESELECT')
for obj in bagian_atap:
    obj.select_set(True)
bpy.context.view_layer.objects.active = bagian_atap[0]
bpy.ops.object.join()

atap_obj = bpy.context.active_object
atap_obj.name = "Atap_Lt2-col"
bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
terapkan_uv_kotak(atap_obj, skala=0.5)

output_glb = r"D:\SEMESTER 3 JTK\KOMGRAF\Praktek\GODOT 3D\Game-3D-KOMGRAF-WeSawIt\Asset\python\sahizidan\atap_lantai_2.glb"
os.makedirs(os.path.dirname(output_glb), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=output_glb,
    export_format='GLB',
    export_yup=True,
)
print("Atap Rumah Sakit Lantai 2 (berlekuk & limas T) berhasil diekspor ke:", output_glb)