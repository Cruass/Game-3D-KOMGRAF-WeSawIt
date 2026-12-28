using Godot;

/// <summary>
/// Pasang skrip ini pada node RayCast3D di dalam Camera3D pemain.
/// Fungsinya mendeteksi objek interaktif di depan pemain dan menjalankan aksi saat tekan [E].
/// </summary>
public partial class InteraksiPemain : RayCast3D
{
	// Hubungkan ke Label di tengah layar (HUD) untuk menampilkan teks seperti "[E] Ambil Kunci"
	[Export] public Label LabelPetunjuk;

	// Hubungkan ke Label di pojok layar (HUD) untuk menampilkan daftar kunci yang dibawa
	[Export] public Label LabelDaftarKunci;

	public override void _Process(double delta)
	{
		// Perbarui daftar kunci yang sedang dibawa pemain di HUD
		if (LabelDaftarKunci != null)
		{
			LabelDaftarKunci.Text = DataPemain.AmbilTeksDaftarKunci();
		}

		// Sembunyikan teks petunjuk dulu di setiap frame
		if (LabelPetunjuk != null)
		{
			LabelPetunjuk.Text = "";
		}

		// Cek apakah RayCast mengenai sesuatu
		if (!IsColliding())
		{
			return;
		}

		// Cek apakah objek yang terkena RayCast mengimplementasikan IInteraktif
		GodotObject objekTerkena = GetCollider();
		if (objekTerkena is IInteraktif objekInteraktif)
		{
			if (LabelPetunjuk != null)
			{
				LabelPetunjuk.Text = objekInteraktif.AmbilTeksPetunjuk();
			}

			// Tekan tombol E untuk berinteraksi
			if (Input.IsPhysicalKeyPressed(Key.E) && !_tombolEDitekan)
			{
				_tombolEDitekan = true;
				objekInteraktif.Interaksi();
			}
		}

		// Reset status tombol E saat dilepas (agar tidak terpencet berkali-kali dalam 1 kali tekan)
		if (!Input.IsPhysicalKeyPressed(Key.E))
		{
			_tombolEDitekan = false;
		}
	}

	private bool _tombolEDitekan = false;
}
