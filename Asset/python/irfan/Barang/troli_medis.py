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


def buat_troli_medis():
    """A-05: Troli Medis (dua baki bertingkat, empat tiang pipa silinder, dan empat roda)."""
    bersihkan_scene()

    # Material stainless steel dan roda karet hitam
    mat_stainless = buat_material("Mat_Stainless", (0.72, 0.75, 0.77, 1.0), metallic=0.85, roughness=0.28)
    mat_roda = buat_material("Mat_Roda_Karet", (0.08, 0.08, 0.09, 1.0), metallic=0.1, roughness=0.85)

    daftar_bagian = []

    # Dimensi troli medis (meter)
    panjang = 0.75   # sumbu X
    lebar = 0.45     # sumbu Y
    radius_roda = 0.045
    tinggi_tiang = 0.80

    # 1. Dua baki balok bertingkat menggunakan loop
    ketinggian_baki = [0.22, 0.78]
    for i, pos_z in enumerate(ketinggian_baki):
        # Alas baki
        alas = buat_balok(
            nama=f"Baki_Alas_{i + 1}",
            lokasi=(0.0, 0.0, pos_z),
            ukuran=(panjang, lebar, 0.03),
            mat=mat_stainless,
        )
        daftar_bagian.append(alas)

        # Pinggiran pengaman tipis di keempat sisi baki
        tebal_tepi = 0.015
        tinggi_tepi = 0.045
        z_tepi = pos_z + 0.025
        daftar_bagian.append(buat_balok(f"Tepi_Depan_{i + 1}", (0.0, lebar / 2, z_tepi), (panjang, tebal_tepi, tinggi_tepi), mat_stainless))
        daftar_bagian.append(buat_balok(f"Tepi_Belakang_{i + 1}", (0.0, -lebar / 2, z_tepi), (panjang, tebal_tepi, tinggi_tepi), mat_stainless))
        daftar_bagian.append(buat_balok(f"Tepi_Kiri_{i + 1}", (-panjang / 2, 0.0, z_tepi), (tebal_tepi, lebar, tinggi_tepi), mat_stainless))
        daftar_bagian.append(buat_balok(f"Tepi_Kanan_{i + 1}", (panjang / 2, 0.0, z_tepi), (tebal_tepi, lebar, tinggi_tepi), mat_stainless))

    # 2. Empat tiang pipa silinder & empat roda kecil di tiap sudut menggunakan loop
    offset_x = panjang / 2 - 0.03
    offset_y = lebar / 2 - 0.03
    koordinat_sudut = [
        (-offset_x, -offset_y),
        (-offset_x, offset_y),
        (offset_x, -offset_y),
        (offset_x, offset_y),
    ]

    for i, (pos_x, pos_y) in enumerate(koordinat_sudut):
        # Tiang pipa vertikal
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16,
            radius=0.015,
            depth=tinggi_tiang,
            location=(pos_x, pos_y, radius_roda * 2 + tinggi_tiang / 2),
        )
        tiang = bpy.context.active_object
        tiang.name = f"Tiang_Pipa_{i + 1}"
        tiang.data.materials.append(mat_stainless)
        daftar_bagian.append(tiang)

        # Roda kecil di bawah tiap tiang (menyentuh lantai Z=0)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16,
            radius=radius_roda,
            depth=0.028,
            location=(pos_x, pos_y, radius_roda),
            rotation=(math.radians(90), 0.0, 0.0),
        )
        roda = bpy.context.active_object
        roda.name = f"Roda_{i + 1}"
        roda.data.materials.append(mat_roda)
        daftar_bagian.append(roda)

    # 3. Pegangan dorong horizontal di sisi kanan atas troli
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=0.013,
        depth=lebar - 0.04,
        location=(offset_x, 0.0, radius_roda * 2 + tinggi_tiang),
        rotation=(math.radians(90), 0.0, 0.0),
    )
    pegangan = bpy.context.active_object
    pegangan.name = "Pegangan_Dorong"
    pegangan.data.materials.append(mat_stainless)
    daftar_bagian.append(pegangan)

    # 4. Gabungkan semua bagian menjadi satu mesh
    bpy.ops.object.select_all(action='DESELECT')
    for obj in daftar_bagian:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = daftar_bagian[0]
    bpy.ops.object.join()

    troli = bpy.context.active_object
    troli.name = "Troli_Medis"
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    return troli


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
    buat_troli_medis()
    ekspor_glb("troli_medis.glb")
