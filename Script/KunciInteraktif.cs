using Godot;

/// <summary>
/// Pasang skrip ini pada StaticBody3D di bawah Kunci_RS (kunci_rs.glb).
/// Saat pemain menekan [E], kunci masuk ke DataPemain lalu objek kunci hilang dari scene.
/// </summary>
public partial class KunciInteraktif : StaticBody3D, IInteraktif
{
	[Export] public string IdKunci = "Kunci_L2_1";
	[Export] public string NamaTampilan = "Kunci Ruang Operasi";
	[Export] public Node3D ObjekKunci;
	[Export] public Label LabelNotifikasi;

	public string AmbilTeksPetunjuk()
	{
		return $"[E] Ambil {NamaTampilan}";
	}

	public void Interaksi()
	{
		DataPemain.TambahKunci(IdKunci, NamaTampilan);
		GD.Print($"Berhasil mengambil: {NamaTampilan} ({IdKunci})");

		if (LabelNotifikasi != null)
		{
			LabelNotifikasi.Text = $"Mendapatkan {NamaTampilan}";
		}

		// Hapus seluruh objek kunci (mesh + collision) agar benar-benar hilang dari scene
		Node targetHapus = ObjekKunci != null ? ObjekKunci : GetParent();
		if (targetHapus != null)
		{
			targetHapus.QueueFree();
		}
		else
		{
			QueueFree();
		}
	}
}
