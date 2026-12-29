import os
import math
import bpy
import bmesh

# ==========================================================
# B-01 · LAMPU NEON PLAFON
# Rumah lampu balok memanjang + 2 tabung silinder bercahaya (emission)
# Origin: (0, 0, 0) tepat di sisi atas (nempel rata ke plafon, menjuntai ke -Z)
# Catatan: Tabung_Neon dipisah dari Rumah_Lampu agar mudah di-script
#          berkedip (trigger JS-1) di Godot!
# ==========================================================

def bersihkan_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)


def buat_material(nama, warna, metallic=0.0, roughness=0.5, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = warna
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if emission is not None:
            bsdf.inputs["Emission Color"].default_value = emission
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def buat_balok(nama, x1, x2, y1, y2, z1, z2, mat, target_list):
    cx, cy, cz = (x1 + x2) / 2.0, (y1 + y2) / 2.0, (z1 + z2) / 2.0
    sx, sy, sz = abs(x2 - x1), abs(y2 - y1), abs(z2 - z1)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    target_list.append(obj)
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


def buat_lampu_neon_plafon():
    bersihkan_scene()

    # Material rumah lampu (besi cat putih pudar RS tua), soket gelap, dan tabung neon emission
    mat_rumah  = buat_material("Mat_Rumah_Neon",  (0.76, 0.78, 0.75, 1.0), metallic=0.25, roughness=0.55)
    mat_soket  = buat_material("Mat_Soket_Neon",  (0.18, 0.19, 0.20, 1.0), metallic=0.15, roughness=0.70)
    mat_neon   = buat_material(
        "Mat_Neon_Emission",
        warna=(0.90, 0.99, 0.95, 1.0),
        metallic=0.0,
        roughness=0.18,
        emission=(0.82, 0.97, 0.90, 1.0),
        emission_strength=4.5,
    )

    bagian_rumah  = []
    bagian_tabung = []

    # Dimensi lampu neon ganda standar RS (satuan meter)
    panjang = 1.24   # sumbu X
    lebar   = 0.24   # sumbu Y
    tinggi  = 0.055  # sumbu Z (ke bawah dari plafon Z = 0)
    hx = panjang / 2.0
    hy = lebar / 2.0

    # 1. Rumah lampu balok memanjang
    buat_balok("Rumah_Utama", -hx, hx, -hy, hy, -tinggi, 0.0, mat_rumah, bagian_rumah)

    # Bibir reflektor tipis di sisi kiri & kanan bawah rumah lampu
    buat_balok("Reflektor_Depan",    -hx, hx, -hy, -hy + 0.014, -tinggi - 0.025, -tinggi, mat_rumah, bagian_rumah)
    buat_balok("Reflektor_Belakang", -hx, hx,  hy - 0.014,  hy, -tinggi - 0.025, -tinggi, mat_rumah, bagian_rumah)
    # Sekat pemisah tengah antar 2 tabung
    buat_balok("Sekat_Tengah",       -hx + 0.03, hx - 0.03, -0.008, 0.008, -tinggi - 0.022, -tinggi, mat_rumah, bagian_rumah)

    # 2. Dua tabung silinder bercahaya (emission) + soket dudukan ujung
    posisi_y_tabung = [-0.055, 0.055]
    panjang_tabung  = panjang - 0.08  # 1.16 m
    z_tabung        = -tinggi - 0.020

    for i, pos_y in enumerate(posisi_y_tabung, start=1):
        # Soket kiri & kanan
        for sisi, label in [(-1, "Kiri"), (1, "Kanan")]:
            sx_pusat = sisi * (panjang_tabung / 2.0 + 0.016)
            buat_balok(
                f"Soket_{i}_{label}",
                sx_pusat - 0.016, sx_pusat + 0.016,
                pos_y - 0.020, pos_y + 0.020,
                z_tabung - 0.020, -tinggi,
                mat_soket, bagian_rumah
            )

        # Tabung neon silinder horizontal sejajar sumbu X
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=20,
            radius=0.016,
            depth=panjang_tabung,
            location=(0.0, pos_y, z_tabung),
            rotation=(0.0, math.radians(90.0), 0.0),
        )
        tabung = bpy.context.active_object
        tabung.name = f"Tabung_Neon_{i}"
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        tabung.data.materials.append(mat_neon)
        bagian_tabung.append(tabung)

    # 3. Gabungkan jadi 2 objek: Rumah_Lampu-col & Tabung_Neon (mudah dikontrol flicker-nya)
    gabung_objek(bagian_rumah,  "Rumah_Lampu-col")
    gabung_objek(bagian_tabung, "Tabung_Neon")


def ekspor_glb(nama_file):
    folder = os.path.dirname(os.path.abspath(__file__))
    path_output = os.path.join(folder, nama_file)
    os.makedirs(folder, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=path_output,
        export_format='GLB',
        export_yup=True,
    )
    print("B-01 Lampu Neon Plafon berhasil diekspor ke:", path_output)


if __name__ == "__main__":
    buat_lampu_neon_plafon()
    ekspor_glb("lampu_neon_plafon.glb")

