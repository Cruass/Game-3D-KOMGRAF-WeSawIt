import os
import bpy


def bersihkan_scene():
    """Menghapus semua objek default di scene."""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()


def buat_material(nama, warna, metallic=0.0, roughness=0.5, emission=0.0):
    """Membuat material sederhana dengan opsi cahaya (emission)."""
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = warna
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if emission > 0.0:
            # Kompatibel untuk Blender 3.x dan 4.x
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = warna
            elif "Emission" in bsdf.inputs:
                bsdf.inputs["Emission"].default_value = warna
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def buat_balok(nama, lokasi, ukuran, mat):
    """Helper sederhana untuk membuat balok dengan ukuran (x, y, z)."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=lokasi)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = ukuran
    obj.data.materials.append(mat)
    return obj


def buat_panel_keypad():
    """A-02: Panel Keypad PIN (boks panel, layar kecil, dan grid tombol 3x4)."""
    bersihkan_scene()

    # Material
    mat_boks = buat_material("Mat_Boks_Panel", (0.18, 0.20, 0.22, 1.0), metallic=0.3, roughness=0.6)
    mat_layar = buat_material("Mat_Layar_LCD", (0.15, 0.55, 0.30, 1.0), roughness=0.2, emission=1.5)
    mat_tombol = buat_material("Mat_Tombol", (0.75, 0.77, 0.78, 1.0), roughness=0.4)
    mat_merah = buat_material("Mat_Tombol_Batal", (0.70, 0.15, 0.15, 1.0), roughness=0.4)
    mat_hijau = buat_material("Mat_Tombol_OK", (0.15, 0.60, 0.22, 1.0), roughness=0.4)

    daftar_bagian = []

    # 1. Boks utama panel dinding (lebar X=0.18m, tebal Y=0.04m, tinggi Z=0.28m)
    boks = buat_balok("Boks_Panel", (0.0, 0.02, 0.0), (0.18, 0.04, 0.28), mat_boks)
    daftar_bagian.append(boks)

    # 2. Layar persegi kecil di bagian atas depan panel
    layar = buat_balok("Layar_Keypad", (0.0, 0.042, 0.085), (0.13, 0.008, 0.055), mat_layar)
    daftar_bagian.append(layar)

    # 3. Grid tombol 3 kolom x 4 baris menggunakan nested loop Python
    jumlah_kolom = 3
    jumlah_baris = 4
    jarak_x = 0.045
    jarak_z = 0.042
    awal_x = -0.045
    awal_z = 0.025

    for baris in range(jumlah_baris):
        for kolom in range(jumlah_kolom):
            pos_x = awal_x + (kolom * jarak_x)
            pos_z = awal_z - (baris * jarak_z)

            # Tombol baris paling bawah kiri = merah (Clear), kanan = hijau (Enter)
            if baris == 3 and kolom == 0:
                mat_pakai = mat_merah
            elif baris == 3 and kolom == 2:
                mat_pakai = mat_hijau
            else:
                mat_pakai = mat_tombol

            tombol = buat_balok(
                nama=f"Tombol_{baris + 1}_{kolom + 1}",
                lokasi=(pos_x, 0.046, pos_z),
                ukuran=(0.032, 0.014, 0.028),
                mat=mat_pakai,
            )
            daftar_bagian.append(tombol)

    # 4. Gabungkan semua bagian menjadi satu mesh
    bpy.ops.object.select_all(action='DESELECT')
    for obj in daftar_bagian:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = daftar_bagian[0]
    bpy.ops.object.join()

    panel = bpy.context.active_object
    panel.name = "Panel_Keypad"
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    return panel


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
    buat_panel_keypad()
    ekspor_glb("panel_keypad.glb")
