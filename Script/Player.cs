using Godot;

public partial class Player : CharacterBody3D
{
	[Export] public float KecepatanJalan = 4.0f;
	[Export] public float KekuatanLoncat = 4.5f;
	[Export] public float SensitivitasMouse = 0.002f;
	[Export] public SpotLight3D Senter;

	private Camera3D _kamera;
	private float _gravitasi = ProjectSettings.GetSetting("physics/3d/default_gravity").AsSingle();

	public override void _Ready()
	{
		// Ambil node Camera3D dan kunci kursor mouse di tengah layar
		_kamera = GetNode<Camera3D>("Camera3D");
		Input.MouseMode = Input.MouseModeEnum.Captured;

		// Jika Senter belum diisi di Inspector, cari otomatis di dalam Camera3D
		if (Senter == null)
		{
			Senter = GetNodeOrNull<SpotLight3D>("Camera3D/Senter");
		}
	}

	public override void _UnhandledInput(InputEvent @event)
	{
		// Gerakkan kamera mengikuti gerakan mouse
		if (@event is InputEventMouseMotion gerakanMouse && Input.MouseMode == Input.MouseModeEnum.Captured)
		{
			// Putar badan player ke kiri/kanan
			RotateY(-gerakanMouse.Relative.X * SensitivitasMouse);

			// Putar kamera ke atas/bawah dan batasi sudutnya (-80 sampai 80 derajat)
			_kamera.RotateX(-gerakanMouse.Relative.Y * SensitivitasMouse);
			Vector3 rotasiKamera = _kamera.Rotation;
			rotasiKamera.X = Mathf.Clamp(rotasiKamera.X, Mathf.DegToRad(-80f), Mathf.DegToRad(80f));
			_kamera.Rotation = rotasiKamera;
		}

		// Tekan F untuk menyalakan atau mematikan senter
		if (@event is InputEventKey tombol && tombol.Pressed && !tombol.Echo && tombol.Keycode == Key.F)
		{
			if (Senter != null)
			{
				Senter.Visible = !Senter.Visible;
			}
		}

		// Tekan ESC untuk melepas atau mengunci kembali kursor mouse
		if (@event.IsActionPressed("ui_cancel"))
		{
			if (Input.MouseMode == Input.MouseModeEnum.Captured)
				Input.MouseMode = Input.MouseModeEnum.Visible;
			else
				Input.MouseMode = Input.MouseModeEnum.Captured;
		}
	}

	public override void _PhysicsProcess(double delta)
	{
		Vector3 kecepatan = Velocity;

		// Terapkan gravitasi jika player tidak sedang menginjak lantai
		if (!IsOnFloor())
		{
			kecepatan.Y -= _gravitasi * (float)delta;
		}
		else if (Input.IsKeyPressed(Key.Space))
		{
			// Loncat saat tombol Spasi ditekan dan player sedang di lantai
			kecepatan.Y = KekuatanLoncat;
		}

		// Baca input tombol WASD
		Vector2 inputGerak = Vector2.Zero;
		if (Input.IsKeyPressed(Key.W)) inputGerak.Y -= 1; // Maju
		if (Input.IsKeyPressed(Key.S)) inputGerak.Y += 1; // Mundur
		if (Input.IsKeyPressed(Key.A)) inputGerak.X -= 1; // Kiri
		if (Input.IsKeyPressed(Key.D)) inputGerak.X += 1; // Kanan

		// Ubah arah input mengikuti arah hadap player
		Vector3 arah = (Transform.Basis * new Vector3(inputGerak.X, 0, inputGerak.Y)).Normalized();

		if (arah != Vector3.Zero)
		{
			kecepatan.X = arah.X * KecepatanJalan;
			kecepatan.Z = arah.Z * KecepatanJalan;
		}
		else
		{
			// Berhenti perlahan saat tidak ada tombol yang ditekan
			kecepatan.X = Mathf.MoveToward(kecepatan.X, 0, KecepatanJalan);
			kecepatan.Z = Mathf.MoveToward(kecepatan.Z, 0, KecepatanJalan);
		}

		Velocity = kecepatan;
		MoveAndSlide();
	}
}
