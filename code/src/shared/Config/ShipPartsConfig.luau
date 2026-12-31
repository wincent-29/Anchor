--!strict
-- Set komponen kapal (vault Content_Lists/Ship_Components_and_Tools 5.1). Satu set = Sail + Cannon + Helm + Figurehead,
-- boleh dicampur. Baru tampilan: bonus stat belum ada.
-- Model: ServerStorage.Assets.ShipComponents.<Id> (dirakit assets/generators/ShipSet.luau).
-- Slot tanpa isi = bawaan kapalnya (layar & kemudi di cetakan kapal, tanpa Figurehead, CannonId di ShipsConfig).

export type Parts = { Sail: string?, Cannon: string?, Helm: string?, Figurehead: string? }
export type Set = { DisplayName: string, Parts: Parts }

return {
	SetOrder = { "Starter", "Marlin" },

	Sets = {
		Starter = { DisplayName = "Starter Set", Parts = {} },
		Marlin = {
			DisplayName = "Marlin Set",
			Parts = {
				Sail = "MarlinSail",
				Cannon = "MarlinCannon",
				Helm = "MarlinWheel",
				Figurehead = "MarlinFigurehead",
			},
		},
	} :: { [string]: Set },
}
