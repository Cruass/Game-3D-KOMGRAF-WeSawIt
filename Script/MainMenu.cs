using Godot;

/// <summary>
/// Pasang skrip ini pada node Control (MainMenu) di dalam CanvasLayer pada main.tscn.
/// Menggunakan KameraMenu di dalam map sebagai latar belakang 3D saat menu tampil.
/// </summary>
public partial class MainMenu : Control
{
	[Export] public Camera3D KameraMenu;     // Drag Camera3D khusus menu (menyorot lobi/koridor RS)
	[Export] public Camera3D KameraPlayer;   // Drag Camera3D milik player (opsional, bisa cari otomatis)
	[Export] public Button TombolMulai;      // Drag Button "Mulai Bermain"
	[Export] public Button TombolKeluar;     // Drag Button "Keluar"

	public override void _Ready()
	{
		// Supaya tombol tetap bisa diklik saat game sedang dijeda (paused)
		ProcessMode = ProcessModeEnum.Always;

		// Hubungkan tombol otomatis
		if (TombolMulai != null)
		{
			TombolMulai.Pressed += MulaiBermain;
		}
		if (TombolKeluar != null)
		{
			TombolKeluar.Pressed += () => GetTree().Quit();
		}

		// Tampilkan menu setelah semua node (termasuk Player) selesai _Ready()
		CallDeferred(nameof(TampilkanMenu));
	}

	public void TampilkanMenu()
	{
		Visible = true;
		GetTree().Paused = true;
		Input.MouseMode = Input.MouseModeEnum.Visible;

		if (KameraMenu != null)
		{
			KameraMenu.Current = true;
		}
	}

	private void MulaiBermain()
	{
		DataPemain.ResetData();
		Visible = false;
		GetTree().Paused = false;
		Input.MouseMode = Input.MouseModeEnum.Captured;

		// Pindah kamera dari KameraMenu ke kamera Player
		if (KameraMenu != null)
		{
			KameraMenu.Current = false;
		}

		if (KameraPlayer != null)
		{
			KameraPlayer.Current = true;
		}
		else
		{
			// Cari otomatis node "Camera3D" milik player jika belum diisi di Inspector
			Camera3D camPlayer = GetTree().CurrentScene?.FindChild("Camera3D", true, false) as Camera3D;
			if (camPlayer != null)
			{
				camPlayer.Current = true;
			}
		}
	}
}
