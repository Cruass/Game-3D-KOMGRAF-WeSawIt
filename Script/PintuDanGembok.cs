using Godot;

/// <summary>
/// Pasang skrip ini pada StaticBody3D milik Pintu Terkunci atau Gembok & Teralis (gembok_teralis.glb).
/// Jika pemain membawa kunci yang sesuai, objek langsung hilang menggunakan QueueFree().
/// </summary>
public partial class PintuDanGembok : StaticBody3D, IInteraktif
{
    [Export] public string IdKunciDibutuhkan = "Kunci_L2_1";
    [Export] public string NamaObjek = "Pintu Ruang Operasi";

    // Isi pesan petunjuk di sini untuk Gembok Teralis Lt. 1 (misal: "Ingat nomor kamar tempatmu memulai!")
    [Export] public string PesanSetelahBuka = "";
    [Export] public Label LabelNotifikasi;

    public string AmbilTeksPetunjuk()
    {
        if (DataPemain.PunyaKunci(IdKunciDibutuhkan))
        {
            return $"[E] Buka {NamaObjek}";
        }
        return $"{NamaObjek} (Terkunci - Butuh {IdKunciDibutuhkan})";
    }

    public void Interaksi()
    {
        if (DataPemain.PunyaKunci(IdKunciDibutuhkan))
        {
            // Hapus kunci dari inventori agar hilang dari tampilan HUD
            DataPemain.PakaiKunci(IdKunciDibutuhkan);
            GD.Print($"{NamaObjek} berhasil dibuka!");

            if (LabelNotifikasi != null && !string.IsNullOrEmpty(PesanSetelahBuka))
            {
                LabelNotifikasi.Text = PesanSetelahBuka;
            }

            // Sesuai GDD: pintu atau gembok/teralis langsung hilang via QueueFree
            QueueFree();
        }
        else
        {
            GD.Print($"{NamaObjek} masih terkunci! Butuh {IdKunciDibutuhkan}");
            if (LabelNotifikasi != null)
            {
                LabelNotifikasi.Text = $"Terkunci! Cari {IdKunciDibutuhkan} terlebih dahulu.";
            }
        }
    }
}
