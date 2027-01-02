using Godot;

/// <summary>
/// Pasang skrip ini di node Area3D yang memiliki CollisionShape3D.
/// Saat Player (CharacterBody3D) masuk ke dalam kotak Area3D, Hantu langsung menghilang.
/// </summary>
public partial class HantuHilangDekat : Area3D
{
	[Export] public Node3D Hantu; // Drag node kuntilanak ke sini di Inspector

	public override void _Ready()
	{
		// Hubungkan event saat ada benda masuk ke dalam Area3D
		BodyEntered += SaatMasukArea;
	}

	private void SaatMasukArea(Node3D benda)
	{
		// Cek apakah yang masuk adalah Player (CharacterBody3D)
		if (benda is CharacterBody3D && Hantu != null)
		{
			Hantu.Visible = false;
		}
	}
}
