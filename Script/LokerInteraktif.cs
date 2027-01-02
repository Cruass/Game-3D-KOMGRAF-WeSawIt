using Godot;

/// <summary>
/// Pasang skrip ini pada StaticBody3D di bawah Pintu_Loker.
/// Tekan [E] untuk membuka (rotasi Y ke 95 derajat) dan tekan [E] lagi untuk menutup (balik ke 0 derajat).
/// Bisa juga diaktifkan sebagai loker jumpscare dengan aset 3D pocong/kuntilanak.
/// </summary>
public partial class LokerInteraktif : StaticBody3D, IInteraktif
{
    [Export] public Node3D PintuLoker;
    [Export] public float SudutBuka = 95.0f;
    [Export] public float DurasiAnimasi = 0.4f;

    // --- Pengaturan Jumpscare (biarkan Off untuk loker biasa) ---
    [Export] public bool AdalahJumpscare = false;
    [Export] public Node3D HantuJumpscare;          // Drag node pocong / kuntilanak di dalam loker
    [Export] public AudioStreamPlayer SuaraJumpscare; // Opsional: suara kaget/teriak
    [Export] public float JarakLompat = 0.7f;       // Jarak hantu melompat keluar ke depan loker
    [Export] public float DurasiTampil = 1.5f;      // Lama hantu muncul sebelum hilang (detik)
    [Export] public bool HantuHadapPlayer = true;   // Jika aktif, hantu selalu menghadap ke kamera player
    [Export] public bool BalikArahHantu = false;    // Centang jika hantu malah membelakangi player

    private bool _sedangTerbuka = false;
    private bool _jumpscareSudahMuncul = false;
    private Tween _animasiAktif;

    public override void _Process(double delta)
    {
        // Selama hantu sedang muncul, putar badannya agar selalu menghadap player
        if (AdalahJumpscare && HantuHadapPlayer && HantuJumpscare != null && HantuJumpscare.Visible)
        {
            Camera3D kamera = GetViewport().GetCamera3D();
            if (kamera != null)
            {
                Vector3 target = kamera.GlobalPosition;
                // Samakan tinggi Y agar pocong tidak miring menunduk/mendongak
                target.Y = HantuJumpscare.GlobalPosition.Y;

                if (HantuJumpscare.GlobalPosition.DistanceSquaredTo(target) > 0.001f)
                {
                    HantuJumpscare.LookAt(target, Vector3.Up, !BalikArahHantu);
                }
            }
        }
    }

    public override void _Ready()
    {
        // Jika PintuLoker belum diisi di Inspector, otomatis pakai induknya (Pintu_Loker)
        if (PintuLoker == null)
        {
            PintuLoker = GetParent() as Node3D;
        }

        // Sembunyikan hantu dulu sebelum loker dibuka
        if (AdalahJumpscare && HantuJumpscare != null)
        {
            HantuJumpscare.Visible = false;
        }
    }

    public string AmbilTeksPetunjuk()
    {
        return _sedangTerbuka ? "[E] Tutup Loker" : "[E] Buka Loker";
    }

    public void Interaksi()
    {
        if (PintuLoker == null)
        {
            return;
        }

        // Balik status buka/tutup
        _sedangTerbuka = !_sedangTerbuka;
        float targetSudut = _sedangTerbuka ? SudutBuka : 0.0f;

        // Hentikan animasi sebelumnya jika masih berjalan agar mulus
        if (_animasiAktif != null && _animasiAktif.IsRunning())
        {
            _animasiAktif.Kill();
        }

        _animasiAktif = CreateTween();
        _animasiAktif.TweenProperty(PintuLoker, "rotation_degrees:y", targetSudut, DurasiAnimasi);

        // Jalankan jumpscare saat loker pertama kali dibuka
        if (_sedangTerbuka && AdalahJumpscare && !_jumpscareSudahMuncul)
        {
            _jumpscareSudahMuncul = true;
            JalankanJumpscare();
        }
    }

    private async void JalankanJumpscare()
    {
        // Kurangi Batas Panik pemain
        DataPemain.KurangiPanik();
        GD.Print($"Jumpscare Loker! Sisa Batas Panik: {DataPemain.BatasPanik}/2");

        // Bunyikan efek suara jika sudah dipasang
        if (SuaraJumpscare != null)
        {
            SuaraJumpscare.Play();
        }

        // Munculkan hantu dan buat melompat cepat keluar dari loker
        if (HantuJumpscare != null)
        {
            Vector3 posisiAwal = HantuJumpscare.Position;
            // Maju sesuai arah hadap hantu (sumbu +Z lokal)
            Vector3 posisiLompat = posisiAwal + (HantuJumpscare.Basis.Z.Normalized() * JarakLompat);

            HantuJumpscare.Visible = true;

            Tween tweenHantu = CreateTween();
            tweenHantu.SetTrans(Tween.TransitionType.Back);
            tweenHantu.SetEase(Tween.EaseType.Out);
            tweenHantu.TweenProperty(HantuJumpscare, "position", posisiLompat, 0.18f);

            // Tunggu sebentar lalu sembunyikan hantunya kembali
            await ToSignal(GetTree().CreateTimer(DurasiTampil), SceneTreeTimer.SignalName.Timeout);

            if (IsInstanceValid(HantuJumpscare))
            {
                HantuJumpscare.Visible = false;
                HantuJumpscare.Position = posisiAwal;
            }
        }
    }
}
