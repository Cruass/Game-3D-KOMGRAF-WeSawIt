using Godot;

/// <summary>
/// Pasang skrip ini pada StaticBody3D milik panel_keypad.glb.
/// Saat ditekan [E], membuka Popup UI Keypad (setelah gembok/teralis terbuka).
/// </summary>
public partial class PanelKeypadInteraktif : StaticBody3D, IInteraktif
{
    // Hubungkan ke node Popup UI yang memakai skrip PopupKeypadUI.cs
    [Export] public PopupKeypadUI PopupKeypad;

    // Opsional: hubungkan ke node gembok_teralis agar pemain harus membuka gembok dulu (Tahap 1)
    [Export] public Node3D GembokTeralis;
    [Export] public Label LabelNotifikasi;

    public string AmbilTeksPetunjuk()
    {
        if (GembokTeralis != null && IsInstanceValid(GembokTeralis))
        {
            return "Buka Gembok Teralis terlebih dahulu!";
        }
        return "[E] Masukkan PIN Keypad";
    }

    public void Interaksi()
    {
        // Tahap 1 harus selesai dulu (gembok sudah hilang)
        if (GembokTeralis != null && IsInstanceValid(GembokTeralis))
        {
            if (LabelNotifikasi != null)
            {
                LabelNotifikasi.Text = "Gembok teralis masih terkunci!";
            }
            return;
        }

        // Tahap 2: buka Popup UI Keypad
        if (PopupKeypad != null)
        {
            PopupKeypad.BukaPopup();
        }
    }
}
