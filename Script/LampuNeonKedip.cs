using Godot;

/// <summary>
/// Efek lampu neon rumah sakit yang berkedip acak (lampu + tabung emission sinkron).
/// Pasang pada root scene lampu_neon_kedip.tscn.
/// Mendukung pemicu kedip cepat (PicuKedipPanik) untuk trigger jumpscare JS-1.
/// </summary>
public partial class LampuNeonKedip : Node3D
{
    [ExportGroup("Referensi Node (Opsional - Auto Detect)")]
    [Export] public Light3D Lampu;
    [Export] public MeshInstance3D TabungNeon;

    [ExportGroup("Pengaturan Cahaya")]
    [Export] public bool KedipAktif = true;
    [Export] public float EnergyMenyala = 1.1f;
    [Export] public float EnergyMati = 0.04f;
    [Export] public float EmissionMenyala = 4.5f;
    [Export] public float EmissionMati = 0.0f;

    [ExportGroup("Pola Kedip Horor")]
    [Export] public float JedaTenangMin = 0.6f;
    [Export] public float JedaTenangMax = 3.0f;
    [Export] public float DurasiKedipMin = 0.04f;
    [Export] public float DurasiKedipMax = 0.14f;
    [Export] public int JumlahKedipMin = 2;
    [Export] public int JumlahKedipMax = 5;

    private readonly RandomNumberGenerator _rng = new();
    private BaseMaterial3D _materialNeon;

    private float _sisaWaktu = 0.0f;
    private int _sisaLangkahKedip = 0;
    private bool _sedangMenyala = true;
    private float _sisaWaktuPanik = 0.0f;

    public override void _Ready()
    {
        _rng.Randomize();

        // Auto-detect Light3D (OmniLight3D / SpotLight3D) jika belum diisi di Inspector
        if (Lampu == null)
        {
            Lampu = FindChild("OmniLight3D", true, false) as Light3D;
            if (Lampu == null)
            {
                foreach (Node child in GetChildren())
                {
                    if (child is Light3D light)
                    {
                        Lampu = light;
                        break;
                    }
                }
            }
        }

        // Auto-detect mesh Tabung_Neon dari lampu_neon_plafon.glb
        if (TabungNeon == null)
        {
            TabungNeon = FindChild("Tabung_Neon", true, false) as MeshInstance3D;
        }

        // Duplikasi material agar tiap lampu di koridor bisa berkedip independen
        if (TabungNeon != null)
        {
            Material matAsli = TabungNeon.GetActiveMaterial(0);
            if (matAsli is BaseMaterial3D baseMat)
            {
                _materialNeon = (BaseMaterial3D)baseMat.Duplicate();
                _materialNeon.EmissionEnabled = true;
                TabungNeon.SetSurfaceOverrideMaterial(0, _materialNeon);
            }
        }

        TerapkanStatusLampu(true);
        _sisaWaktu = _rng.RandfRange(JedaTenangMin, JedaTenangMax);
    }

    public override void _Process(double delta)
    {
        float dt = (float)delta;

        // Mode kedip cepat (untuk trigger JS-1)
        if (_sisaWaktuPanik > 0.0f)
        {
            _sisaWaktuPanik -= dt;
            _sisaWaktu -= dt;
            if (_sisaWaktu <= 0.0f)
            {
                _sedangMenyala = !_sedangMenyala;
                TerapkanStatusLampu(_sedangMenyala);
                _sisaWaktu = _rng.RandfRange(0.03f, 0.09f);
            }

            if (_sisaWaktuPanik <= 0.0f)
            {
                _sedangMenyala = true;
                TerapkanStatusLampu(true);
                _sisaWaktu = _rng.RandfRange(JedaTenangMin, JedaTenangMax);
            }
            return;
        }

        if (!KedipAktif)
        {
            return;
        }

        _sisaWaktu -= dt;
        if (_sisaWaktu > 0.0f)
        {
            return;
        }

        if (_sisaLangkahKedip <= 0)
        {
            // Mulai satu rangkaian kedip cepat (misal 2-5 kali mati-nyala beruntun)
            int jumlahKedip = _rng.RandiRange(JumlahKedipMin, JumlahKedipMax);
            _sisaLangkahKedip = jumlahKedip * 2;
        }

        _sedangMenyala = !_sedangMenyala;
        TerapkanStatusLampu(_sedangMenyala);
        _sisaLangkahKedip--;

        if (_sisaLangkahKedip <= 0)
        {
            // Kembali menyala tenang sebelum rangkaian kedip berikutnya
            _sedangMenyala = true;
            TerapkanStatusLampu(true);
            _sisaWaktu = _rng.RandfRange(JedaTenangMin, JedaTenangMax);
        }
        else
        {
            _sisaWaktu = _rng.RandfRange(DurasiKedipMin, DurasiKedipMax);
        }
    }

    private void TerapkanStatusLampu(bool menyala)
    {
        if (Lampu != null)
        {
            float faktorAcak = menyala ? _rng.RandfRange(0.85f, 1.05f) : 1.0f;
            Lampu.LightEnergy = menyala ? EnergyMenyala * faktorAcak : EnergyMati;
        }

        if (_materialNeon != null)
        {
            _materialNeon.EmissionEnergyMultiplier = menyala ? EmissionMenyala : EmissionMati;
        }
    }

    /// <summary>
    /// Panggil metode ini dari skrip trigger JS-1 untuk memicu efek lampu berkedip cepat.
    /// </summary>
    public void PicuKedipPanik(float durasi = 1.8f)
    {
        _sisaWaktuPanik = durasi;
        _sisaWaktu = 0.0f;
    }

    /// <summary>
    /// Menghentikan kedip dan memaksa lampu tetap menyala atau mati total.
    /// </summary>
    public void AturStatusTetap(bool menyala)
    {
        KedipAktif = false;
        _sisaWaktuPanik = 0.0f;
        _sisaLangkahKedip = 0;
        _sedangMenyala = menyala;
        TerapkanStatusLampu(menyala);
    }
}

