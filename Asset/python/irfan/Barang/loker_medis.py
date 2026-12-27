import os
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


def gabung_objek(daftar_objek, nama_hasil, titik_origin):
    """Menggabungkan daftar objek menjadi satu mesh dan mengatur titik origin-nya."""
    bpy.ops.object.select_all(action='DESELECT')
    for obj in daftar_objek:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = daftar_objek[0]
    bpy.ops.object.join()

    hasil = bpy.context.active_object
    hasil.name = nama_hasil
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Pindahkan origin (titik poros rotasi) ke posisi yang diinginkan
    bpy.context.scene.cursor.location = titik_origin
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    return hasil


def buat_loker_medis():
    """
    A-03: Loker Obat Medis
    Dipisah menjadi 2 objek dalam 1 file .glb agar pintu bisa dibuka di Godot:
    - Badan_Loker : lemari + 2 sekat rak dalam (diam)
    - Pintu_Loker : pintu + ventilasi + gagang (poros/origin di engsel kiri)
    """
    bersihkan_scene()

    # Material besi rumah sakit kusam
    mat_badan = buat_material("Mat_Loker_Badan", (0.48, 0.54, 0.52, 1.0), metallic=0.4, roughness=0.55)
    mat_pintu = buat_material("Mat_Loker_Pintu", (0.55, 0.61, 0.59, 1.0), metallic=0.4, roughness=0.5)
    mat_gelap = buat_material("Mat_Loker_Gelap", (0.12, 0.14, 0.15, 1.0), metallic=0.7, roughness=0.4)

    # Ukuran utama loker (meter): lebar 0.55, dalam 0.50, tinggi 1.85
    lebar = 0.55
    dalam = 0.50
    tinggi = 1.85
    tebal = 0.03

    # === 1. BAGIAN BADAN LOKER (DIAM) ===
    bagian_badan = [
        buat_balok("Dinding_Kiri", (-lebar / 2 + tebal / 2, 0.0, tinggi / 2), (tebal, dalam, tinggi), mat_badan),
        buat_balok("Dinding_Kanan", (lebar / 2 - tebal / 2, 0.0, tinggi / 2), (tebal, dalam, tinggi), mat_badan),
        buat_balok("Dinding_Belakang", (0.0, -dalam / 2 + tebal / 2, tinggi / 2), (lebar, tebal, tinggi), mat_badan),
        buat_balok("Alas_Bawah", (0.0, 0.0, tebal / 2), (lebar, dalam, tebal), mat_badan),
        buat_balok("Tutup_Atas", (0.0, 0.0, tinggi - tebal / 2), (lebar, dalam, tebal), mat_badan),
    ]

    # Sekat rak bagian dalam (2 tingkat) menggunakan loop
    for i, pos_z in enumerate([0.62, 1.24]):
        sekat = buat_balok(
            nama=f"Sekat_Dalam_{i + 1}",
            lokasi=(0.0, -0.01, pos_z),
            ukuran=(lebar - tebal * 2, dalam - tebal * 2, 0.025),
            mat=mat_badan,
        )
        bagian_badan.append(sekat)

    badan_loker = gabung_objek(bagian_badan, "Badan_Loker", titik_origin=(0.0, 0.0, 0.0))

    # === 2. BAGIAN PINTU LOKER (BISA DIBUKA DI ENGSEL KIRI) ===
    posisi_depan_y = dalam / 2 + 0.012
    lebar_pintu = lebar - 0.03

    bagian_pintu = []

    # Daun pintu
    pintu = buat_balok(
        nama="Daun_Pintu",
        lokasi=(0.0, posisi_depan_y, tinggi / 2),
        ukuran=(lebar_pintu, 0.025, tinggi - 0.04),
        mat=mat_pintu,
    )
    bagian_pintu.append(pintu)

    # Ventilasi balok di bagian atas pintu (4 bilah) menggunakan loop
    for i in range(4):
        pos_z = 1.66 - (i * 0.045)
        ventilasi = buat_balok(
            nama=f"Ventilasi_{i + 1}",
            lokasi=(0.0, posisi_depan_y + 0.014, pos_z),
            ukuran=(0.30, 0.01, 0.018),
            mat=mat_gelap,
        )
        bagian_pintu.append(ventilasi)

    # Gagang kecil di sisi kanan pintu
    gagang = buat_balok(
        nama="Gagang_Loker",
        lokasi=(0.20, posisi_depan_y + 0.025, 1.00),
        ukuran=(0.022, 0.035, 0.11),
        mat=mat_gelap,
    )
    bagian_pintu.append(gagang)

    # Origin pintu ditaruh tepat di tepi kiri (engsel kiri) agar mudah diputar di Godot
    engsel_kiri = (-lebar_pintu / 2, posisi_depan_y, 0.0)
    pintu_loker = gabung_objek(bagian_pintu, "Pintu_Loker", titik_origin=engsel_kiri)

    # Kembalikan 3D cursor ke pusat scene
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)

    return badan_loker, pintu_loker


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
    buat_loker_medis()
    ekspor_glb("loker_medis.glb")
