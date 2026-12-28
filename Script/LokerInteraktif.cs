using Godot;

/// <summary>
/// Pasang skrip ini pada StaticBody3D di bawah Pintu_Loker.
/// Tekan [E] untuk membuka (rotasi Y ke 95 derajat) dan tekan [E] lagi untuk menutup (balik ke 0 derajat).
/// </summary>
public partial class LokerInteraktif : StaticBody3D, IInteraktif
{
    [Export] public Node3D PintuLoker;
    [Export] public float SudutBuka = 95.0f;
    [Export] public float DurasiAnimasi = 0.4f;

    private bool _sedangTerbuka = false;
    private Tween _animasiAktif;

    public override void _Ready()
    {
        // Jika PintuLoker belum diisi di Inspector, otomatis pakai induknya (Pintu_Loker)
        if (PintuLoker == null)
        {
            PintuLoker = GetParent() as Node3D;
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
    }
}
