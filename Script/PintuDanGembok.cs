using Godot;

public partial class PintuDanGembok : StaticBody3D, IInteraktif
{
	[Export] public bool ButuhKunci = true;
	[Export] public string IdKunciDibutuhkan = "Kunci_L2_1";
	[Export] public string NamaObjek = "Pintu Ruang Operasi";

	// False = pintu berayun buka-tutup di engsel (tetap ada). True = langsung hilang via QueueFree (untuk Gembok/Teralis).
	[Export] public bool HilangSaatDibuka = false;

	// Pengaturan animasi engsel pintu (hanya dipakai jika HilangSaatDibuka = false)
	[Export] public float SudutBuka = 90.0f;         // Ubah ke -90 jika ingin berayun ke arah sebaliknya
	[Export] public float DurasiAnimasi = 0.45f;     // Kecepatan buka-tutup pintu (detik)
	[Export] public float OffsetEngselX = -0.55f;    // Sisi engsel kiri pintu_bangsal.glb (lebar daun 1.10 m)

	// Opsional: jika kosong, otomatis memakai GetParent() (misal Daun_Pintu beserta kaca & collider-nya)
	[Export] public Node3D ObjekTarget;

	// Isi pesan petunjuk di sini untuk Gembok Teralis Lt. 1 (misal: "Ingat nomor kamar tempatmu memulai!")
	[Export] public string PesanSetelahBuka = "";
	[Export] public Label LabelNotifikasi;

	private bool _sudahTidakTerkunci = false;
	private bool _sedangTerbuka = false;
	private bool _sedangBergerak = false;
	private Node3D _engsel;
	private float _sudutTutupY = 0.0f;

	public override void _Ready()
	{
		_sudahTidakTerkunci = !ButuhKunci;

		if (!HilangSaatDibuka)
		{
			// Tunda 1 frame agar parent selesai _Ready() sebelum membuat node engsel
			CallDeferred(nameof(SiapkanEngsel));
		}
	}

	private void SiapkanEngsel()
	{
		Node3D target = ObjekTarget != null ? ObjekTarget : GetParent() as Node3D;
		if (target == null || target.GetParent() == null)
		{
			return;
		}

		Node parentAsli = target.GetParent();

		// Buat poros engsel tepat di tepi kiri daun pintu (0 mm pergeseran visual!)
		_engsel = new Node3D();
		_engsel.Name = target.Name + "_Engsel";
		_engsel.Transform = target.Transform * new Transform3D(Basis.Identity, new Vector3(OffsetEngselX, 0f, 0f));

		parentAsli.AddChild(_engsel);
		target.Reparent(_engsel, true);

		_sudutTutupY = _engsel.RotationDegrees.Y;
	}

	public string AmbilTeksPetunjuk()
	{
		if (HilangSaatDibuka)
		{
			if (!ButuhKunci || DataPemain.PunyaKunci(IdKunciDibutuhkan))
			{
				return $"[E] Buka {NamaObjek}";
			}
			return $"{NamaObjek} (Terkunci - Butuh {IdKunciDibutuhkan})";
		}

		if (!_sudahTidakTerkunci)
		{
			if (DataPemain.PunyaKunci(IdKunciDibutuhkan))
			{
				return $"[E] Buka Kunci {NamaObjek}";
			}
			return $"{NamaObjek} (Terkunci - Butuh {IdKunciDibutuhkan})";
		}

		return _sedangTerbuka ? $"[E] Tutup {NamaObjek}" : $"[E] Buka {NamaObjek}";
	}

	public void Interaksi()
	{
		// Mode 1: Hilang saat dibuka (khusus Gembok & Teralis)
		if (HilangSaatDibuka)
		{
			if (!ButuhKunci || DataPemain.PunyaKunci(IdKunciDibutuhkan))
			{
				if (ButuhKunci)
				{
					DataPemain.PakaiKunci(IdKunciDibutuhkan);
				}

				GD.Print($"{NamaObjek} berhasil dibuka!");
				TampilkanNotifikasi(PesanSetelahBuka);

				Node targetHapus = ObjekTarget != null ? ObjekTarget : GetParent();
				if (targetHapus != null)
				{
					targetHapus.QueueFree();
				}
				else
				{
					QueueFree();
				}
			}
			else
			{
				GD.Print($"{NamaObjek} masih terkunci! Butuh {IdKunciDibutuhkan}");
				TampilkanNotifikasi($"Terkunci! Cari {IdKunciDibutuhkan} terlebih dahulu.");
			}
			return;
		}

		// Mode 2: Pintu tetap ada dan berayun buka-tutup pada engselnya
		if (_sedangBergerak)
		{
			return;
		}

		// Cek kunci jika pintu masih terkunci
		if (!_sudahTidakTerkunci)
		{
			if (DataPemain.PunyaKunci(IdKunciDibutuhkan))
			{
				DataPemain.PakaiKunci(IdKunciDibutuhkan);
				_sudahTidakTerkunci = true;
				GD.Print($"{NamaObjek} berhasil dibuka kuncinya!");
				TampilkanNotifikasi(PesanSetelahBuka);
			}
			else
			{
				GD.Print($"{NamaObjek} masih terkunci! Butuh {IdKunciDibutuhkan}");
				TampilkanNotifikasi($"Terkunci! Cari {IdKunciDibutuhkan} terlebih dahulu.");
				return;
			}
		}

		// Toggle animasi buka / tutup pintu secara mulus
		if (_engsel == null)
		{
			SiapkanEngsel();
			if (_engsel == null)
			{
				return;
			}
		}

		_sedangTerbuka = !_sedangTerbuka;
		_sedangBergerak = true;

		float targetSudutY = _sedangTerbuka ? _sudutTutupY + SudutBuka : _sudutTutupY;
		Vector3 targetRotasi = new Vector3(_engsel.RotationDegrees.X, targetSudutY, _engsel.RotationDegrees.Z);

		Tween tween = CreateTween();
		tween.SetTrans(Tween.TransitionType.Cubic);
		tween.SetEase(Tween.EaseType.Out);
		tween.TweenProperty(_engsel, "rotation_degrees", targetRotasi, DurasiAnimasi);
		tween.Finished += () => { _sedangBergerak = false; };
	}

	private void TampilkanNotifikasi(string pesan)
	{
		if (LabelNotifikasi != null && !string.IsNullOrEmpty(pesan))
		{
			LabelNotifikasi.Text = pesan;
		}
	}
}
