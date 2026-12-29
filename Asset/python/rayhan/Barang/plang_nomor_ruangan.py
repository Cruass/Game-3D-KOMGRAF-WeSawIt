import os
import math
import bpy
import bmesh

# ==========================================================
# B-03 · PLANG NOMOR RUANGAN RS
# Papan bingkai dinding atas/samping pintu dengan bidang datar
# ber-UV [0..1] penuh untuk tekstur nomor ('204', '202', '201', '102', '101').
# Origin: (0, 0, 0) tepat di sisi belakang tengah (nempel rata ke dinding)
# Menghadap depan = arah -Y (di Godot = +Z)
# ==========================================================

def bersihkan_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)


def buat_material(nama, warna, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = warna
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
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


def buat_bidang_nomor(nama, lebar, tinggi, y_depan, mat):
    """Membuat bidang datar menghadap -Y (Godot +Z) dengan UV [0..1] tegak lurus."""
    hx = lebar / 2.0
    hz = tinggi / 2.0

    mesh = bpy.data.meshes.new(nama)
    obj = bpy.data.objects.new(nama, mesh)
    bpy.context.collection.objects.link(obj)

    bm = bmesh.new()
    # Urutan CCW dilihat dari depan (-Y menuju +Y) sehingga normal mengarah ke -Y
    v_bl = bm.verts.new((-hx, y_depan, -hz))  # kiri bawah  -> UV (0, 0)
    v_br = bm.verts.new(( hx, y_depan, -hz))  # kanan bawah -> UV (1, 0)
    v_tr = bm.verts.new(( hx, y_depan,  hz))  # kanan atas  -> UV (1, 1)
    v_tl = bm.verts.new((-hx, y_depan,  hz))  # kiri atas   -> UV (0, 1)

    face = bm.faces.new((v_bl, v_br, v_tr, v_tl))
    uv_layer = bm.loops.layers.uv.verify()
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for loop, uv in zip(face.loops, uvs):
        loop[uv_layer].uv = uv

    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    obj.data.materials.append(mat)
    return obj


def buat_plang_nomor_ruangan():
    bersihkan_scene()

    mat_bingkai = buat_material("Mat_Plang_Bingkai", (0.14, 0.17, 0.16, 1.0), metallic=0.65, roughness=0.40)
    mat_baut    = buat_material("Mat_Plang_Baut",    (0.62, 0.64, 0.65, 1.0), metallic=0.85, roughness=0.30)
    mat_bidang  = buat_material("Mat_Bidang_Nomor",  (0.90, 0.92, 0.88, 1.0), metallic=0.00, roughness=0.50)

    bagian_bingkai = []

    # Dimensi plang ruangan RS (satuan meter)
    lebar   = 0.38   # sumbu X
    tinggi  = 0.20   # sumbu Z
    tebal   = 0.018  # sumbu Y (menjorok ke -Y)
    bingkai = 0.018  # lebar pinggiran bingkai

    hx = lebar / 2.0
    hz = tinggi / 2.0

    # 1. Papan dasar belakang (nempel di dinding Y = 0)
    buat_balok("Papan_Dasar", -hx, hx, -tebal, 0.0, -hz, hz, mat_bingkai, bagian_bingkai)

    # 2. Bingkai timbul di keempat sisi
    tebal_bingkai_depan = 0.009
    y_b_depan = -tebal - tebal_bingkai_depan
    buat_balok("Bingkai_Atas",  -hx, hx, y_b_depan, -tebal,  hz - bingkai, hz, mat_bingkai, bagian_bingkai)
    buat_balok("Bingkai_Bawah", -hx, hx, y_b_depan, -tebal, -hz, -hz + bingkai, mat_bingkai, bagian_bingkai)
    buat_balok("Bingkai_Kiri",  -hx, -hx + bingkai, y_b_depan, -tebal, -hz + bingkai, hz - bingkai, mat_bingkai, bagian_bingkai)
    buat_balok("Bingkai_Kanan",  hx - bingkai, hx,  y_b_depan, -tebal, -hz + bingkai, hz - bingkai, mat_bingkai, bagian_bingkai)

    # 3. Empat baut kecil di tiap sudut bingkai
    bx = hx - bingkai / 2.0
    bz = hz - bingkai / 2.0
    for i, (px, pz) in enumerate([(-bx, -bz), (bx, -bz), (-bx, bz), (bx, bz)], start=1):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=12,
            radius=0.0045,
            depth=0.005,
            location=(px, y_b_depan - 0.0015, pz),
            rotation=(math.radians(90.0), 0.0, 0.0),
        )
        baut = bpy.context.active_object
        baut.name = f"Baut_{i}"
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        baut.data.materials.append(mat_baut)
        bagian_bingkai.append(baut)

    gabung_objek(bagian_bingkai, "Bingkai_Plang-col")

    # 4. Bidang datar terpisah di depan papan dasar khusus untuk tekstur nomor ruangan
    lebar_dalam  = lebar - 2.0 * bingkai
    tinggi_dalam = tinggi - 2.0 * bingkai
    buat_bidang_nomor("Bidang_Nomor", lebar_dalam, tinggi_dalam, y_depan=-tebal - 0.002, mat=mat_bidang)


def ekspor_glb(nama_file):
    folder = os.path.dirname(os.path.abspath(__file__))
    path_output = os.path.join(folder, nama_file)
    os.makedirs(folder, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=path_output,
        export_format='GLB',
        export_yup=True,
    )
    print("B-03 Plang Nomor Ruangan RS berhasil diekspor ke:", path_output)


if __name__ == "__main__":
    buat_plang_nomor_ruangan()
    ekspor_glb("plang_nomor_ruangan.glb")

