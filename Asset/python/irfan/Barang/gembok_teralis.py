import os
import math
import bpy


def bersihkan_scene():
    """Menghapus semua objek default di scene."""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()


def buat_material(nama, warna, metallic=0.0, roughness=0.5):
    """Membuat material sederhana dengan Principled BSDF."""
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = warna
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def buat_balok(nama, lokasi, ukuran, mat):
    """Helper sederhana untuk membuat balok dengan ukuran (x, y, z)."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=lokasi)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = ukuran
    obj.data.materials.append(mat)
    return obj


def buat_gembok_teralis():
    """A-04: Gembok & Teralis Keluar (rangka balok, deretan besi silinder, gembok chamfer + torus)."""
    bersihkan_scene()

    # Material
    mat_besi = buat_material("Mat_Besi_Teralis", (0.15, 0.16, 0.17, 1.0), metallic=0.85, roughness=0.45)
    mat_gembok = buat_material("Mat_Badan_Gembok", (0.72, 0.54, 0.18, 1.0), metallic=0.85, roughness=0.35)
    mat_pengait = buat_material("Mat_Pengait_Gembok", (0.65, 0.67, 0.70, 1.0), metallic=0.9, roughness=0.25)

    daftar_bagian = []

    # Ukuran teralis pintu keluar (meter)
    lebar = 1.40
    tinggi = 2.20
    tebal_rangka = 0.06

    # 1. Rangka balok teralis (tiang kiri, tiang kanan, palang atas, tengah, bawah)
    daftar_bagian.append(buat_balok("Rangka_Kiri", (-lebar / 2, 0.0, tinggi / 2), (tebal_rangka, tebal_rangka, tinggi), mat_besi))
    daftar_bagian.append(buat_balok("Rangka_Kanan", (lebar / 2, 0.0, tinggi / 2), (tebal_rangka, tebal_rangka, tinggi), mat_besi))
    daftar_bagian.append(buat_balok("Palang_Atas", (0.0, 0.0, tinggi - tebal_rangka / 2), (lebar + tebal_rangka, tebal_rangka, tebal_rangka), mat_besi))
    daftar_bagian.append(buat_balok("Palang_Tengah", (0.0, 0.0, tinggi * 0.50), (lebar, tebal_rangka * 0.9, tebal_rangka * 0.9), mat_besi))
    daftar_bagian.append(buat_balok("Palang_Bawah", (0.0, 0.0, tebal_rangka / 2), (lebar + tebal_rangka, tebal_rangka, tebal_rangka), mat_besi))

    # 2. Deretan batang silinder besi vertikal menggunakan loop Python (7 batang)
    jumlah_batang = 7
    jarak = lebar / (jumlah_batang + 1)
    for i in range(1, jumlah_batang + 1):
        pos_x = -lebar / 2 + (i * jarak)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=12,
            radius=0.016,
            depth=tinggi - tebal_rangka,
            location=(pos_x, 0.0, tinggi / 2),
        )
        batang = bpy.context.active_object
        batang.name = f"Batang_Teralis_{i}"
        batang.data.materials.append(mat_besi)
        daftar_bagian.append(batang)

    # 3. Gembok di bagian tengah palang (menghadap depan +Y)
    gembok_y = 0.065
    gembok_z = tinggi * 0.50 - 0.08

    # Badan gembok dengan modifier Bevel agar sudutnya chamfer
    badan_gembok = buat_balok("Badan_Gembok", (0.0, gembok_y, gembok_z), (0.11, 0.055, 0.12), mat_gembok)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel = badan_gembok.modifiers.new(name="Chamfer", type='BEVEL')
    bevel.width = 0.012
    bevel.segments = 1
    bpy.context.view_layer.objects.active = badan_gembok
    bpy.ops.object.modifier_apply(modifier="Chamfer")
    daftar_bagian.append(badan_gembok)

    # Pengait gembok (torus yang setengah bawahnya masuk ke badan gembok)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.038,
        minor_radius=0.010,
        major_segments=24,
        minor_segments=12,
        location=(0.0, gembok_y, gembok_z + 0.065),
        rotation=(math.radians(90), 0.0, 0.0),
    )
    pengait = bpy.context.active_object
    pengait.name = "Pengait_Gembok"
    pengait.data.materials.append(mat_pengait)
    daftar_bagian.append(pengait)

    # 4. Gabungkan semua bagian menjadi satu mesh
    bpy.ops.object.select_all(action='DESELECT')
    for obj in daftar_bagian:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = daftar_bagian[0]
    bpy.ops.object.join()

    teralis = bpy.context.active_object
    teralis.name = "Gembok_Teralis"
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    return teralis


def ekspor_glb(nama_file):
    """Menyimpan hasil model 3D ke format .glb di folder yang sama dengan skrip."""
    if "__file__" in globals():
        folder = os.path.dirname(os.path.abspath(__file__))
    else:
        folder = bpy.path.abspath("//") or os.getcwd()

    path_output = os.path.join(folder, nama_file)
    bpy.ops.export_scene.gltf(filepath=path_output, export_format='GLB')
    print(f"Berhasil ekspor: {path_output}")


if __name__ == "__main__":
    buat_gembok_teralis()
    ekspor_glb("gembok_teralis.glb")
