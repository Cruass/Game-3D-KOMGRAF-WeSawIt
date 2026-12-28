using System.Collections.Generic;
using System.Text;

/// <summary>
/// Menyimpan data pemain selama bermain (kunci yang sudah diambil & Batas Panik).
/// Berbentuk static agar mudah diakses dari skrip mana saja tanpa perlu setting Autoload.
/// </summary>
public static class DataPemain
{
    // Daftar ID kunci yang sedang dibawa pemain (misal: "Kunci_L2_1", "Kunci_L2_2", dst.)
    public static HashSet<string> DaftarKunci = new HashSet<string>();

    // Menyimpan nama tampilan kunci agar rapi saat ditampilkan di layar (HUD)
    public static Dictionary<string, string> NamaKunci = new Dictionary<string, string>();

    // Sesuai GDD: Batas Panik maksimal 2 (habis = Game Over)
    public static int BatasPanik = 2;

    public static void TambahKunci(string idKunci, string namaTampilan = "")
    {
        DaftarKunci.Add(idKunci);
        NamaKunci[idKunci] = string.IsNullOrWhiteSpace(namaTampilan) ? idKunci : namaTampilan;
    }

    public static bool PunyaKunci(string idKunci)
    {
        return DaftarKunci.Contains(idKunci);
    }

    /// <summary>
    /// Hapus kunci dari inventori setelah dipakai membuka pintu/gembok.
    /// </summary>
    public static void PakaiKunci(string idKunci)
    {
        DaftarKunci.Remove(idKunci);
        NamaKunci.Remove(idKunci);
    }

    /// <summary>
    /// Mengembalikan teks daftar kunci untuk ditampilkan di HUD (kosong jika tidak membawa kunci).
    /// </summary>
    public static string AmbilTeksDaftarKunci()
    {
        if (DaftarKunci.Count == 0)
        {
            return "";
        }

        StringBuilder teks = new StringBuilder("Kunci dibawa:");
        foreach (string id in DaftarKunci)
        {
            string nama = NamaKunci.TryGetValue(id, out string nilai) ? nilai : id;
            teks.Append($"\n- {nama}");
        }
        return teks.ToString();
    }

    public static void KurangiPanik()
    {
        BatasPanik -= 1;
        if (BatasPanik < 0)
        {
            BatasPanik = 0;
        }
    }

    /// <summary>
    /// Panggil ini saat menekan tombol "Mulai Bermain" atau "Main Lagi".
    /// </summary>
    public static void ResetData()
    {
        DaftarKunci.Clear();
        NamaKunci.Clear();
        BatasPanik = 2;
    }
}
