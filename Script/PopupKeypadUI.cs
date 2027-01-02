using Godot;

/// <summary>
/// Pasang skrip ini pada node Control (Popup UI Keypad 3 digit).
/// PENTING: Set Process Mode node ini ke "Always" di Inspector agar tetap bisa diklik saat game dijeda.
/// </summary>
public partial class PopupKeypadUI : Control
{
    [Export] public string PinBenar = "204";
    [Export] public Label LabelTampilanPin;
    [Export] public Label LabelStatus;

    // Hubungkan ke Pintu Keluar utama agar hilang saat PIN benar
    [Export] public Node3D PintuKeluar;
    [Export] public string SceneMenang = "res://scenes/menang.tscn";

    private string _inputSaatIni = "";

    public override void _Ready()
    {
        Visible = false;
        ProcessMode = ProcessModeEnum.Always;
        HubungkanTombolOtomatis(this);
    }

    /// <summary>
    /// Otomatis menghubungkan semua node Button di dalam popup berdasarkan teksnya ("0"-"9", "Hapus", "OK", "Tutup"),
    /// supaya tidak perlu menyambungkan signal satu per satu di Inspector.
    /// </summary>
    private void HubungkanTombolOtomatis(Node induk)
    {
        foreach (Node anak in induk.GetChildren())
        {
            if (anak is Button tombol && tombol.GetSignalConnectionList(BaseButton.SignalName.Pressed).Count == 0)
            {
                string teks = tombol.Text.Trim();
                if (teks.Length == 1 && char.IsDigit(teks[0]))
                {
                    string angka = teks;
                    tombol.Pressed += () => TekanAngka(angka);
                }
                else if (teks.Equals("Hapus", System.StringComparison.OrdinalIgnoreCase) || teks.Equals("C", System.StringComparison.OrdinalIgnoreCase))
                {
                    tombol.Pressed += TekanHapus;
                }
                else if (teks.Equals("OK", System.StringComparison.OrdinalIgnoreCase) || teks.Equals("Enter", System.StringComparison.OrdinalIgnoreCase))
                {
                    tombol.Pressed += TekanOk;
                }
                else if (teks.Equals("Tutup", System.StringComparison.OrdinalIgnoreCase) || teks.Equals("Batal", System.StringComparison.OrdinalIgnoreCase))
                {
                    tombol.Pressed += TutupPopup;
                }
            }

            HubungkanTombolOtomatis(anak);
        }
    }

    public override void _UnhandledInput(InputEvent @event)
    {
        // Tutup popup jika pemain menekan tombol Esc
        if (Visible && @event is InputEventKey key && key.Pressed && key.Keycode == Key.Escape)
        {
            TutupPopup();
        }
    }

    public void BukaPopup()
    {
        _inputSaatIni = "";
        PerbaruiTampilan();
        if (LabelStatus != null)
        {
            LabelStatus.Text = "Masukkan 3 digit PIN";
        }

        Visible = true;
        GetTree().Paused = true;
        Input.MouseMode = Input.MouseModeEnum.Visible;
    }

    public void TutupPopup()
    {
        Visible = false;
        GetTree().Paused = false;
        Input.MouseMode = Input.MouseModeEnum.Captured;
    }

    /// <summary>
    /// Hubungkan sinyal pressed() tombol angka 0-9 ke fungsi ini (dengan argumen "0" sampai "9").
    /// </summary>
    public void TekanAngka(string angka)
    {
        if (_inputSaatIni.Length >= 3)
        {
            return;
        }
        _inputSaatIni += angka;
        PerbaruiTampilan();
    }

    /// <summary>
    /// Hubungkan ke tombol Clear / Hapus.
    /// </summary>
    public void TekanHapus()
    {
        _inputSaatIni = "";
        PerbaruiTampilan();
        if (LabelStatus != null)
        {
            LabelStatus.Text = "";
        }
    }

    /// <summary>
    /// Hubungkan ke tombol OK / Enter.
    /// </summary>
    public void TekanOk()
    {
        if (_inputSaatIni == PinBenar)
        {
            GD.Print("PIN Benar! Pintu Keluar terbuka.");
            TutupPopup();

            // Hapus pintu keluar via QueueFree
            if (PintuKeluar != null && IsInstanceValid(PintuKeluar))
            {
                PintuKeluar.QueueFree();
            }

            // Pindah ke Layar Menang
            if (ResourceLoader.Exists(SceneMenang))
            {
                Input.MouseMode = Input.MouseModeEnum.Visible;
                GetTree().ChangeSceneToFile(SceneMenang);
            }
        }
        else
        {
            if (LabelStatus != null)
            {
                LabelStatus.Text = "PIN Salah! Coba lagi.";
            }
            _inputSaatIni = "";
            PerbaruiTampilan();
        }
    }

    private void PerbaruiTampilan()
    {
        if (LabelTampilanPin != null)
        {
            // Tampilkan strip "-" untuk digit yang belum diisi, misal "20-"
            LabelTampilanPin.Text = _inputSaatIni.PadRight(3, '-');
        }
    }
}
