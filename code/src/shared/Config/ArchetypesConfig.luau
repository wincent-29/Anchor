--!strict
-- Archetype senjata = kerangka serangan biasa yang dipakai bersama (vault Content_Lists/Ship_Components_and_Tools 6.3).
-- Yang sama: jumlah tangan & urutan arah pukulan. Yang tetap per senjata: cara memegang, tempo, dan Active Skill.
-- Dipakai ToolsConfig (memeriksa tiap senjata) dan assets/animations/source/weapons.py (skrip Blender).
-- Swings: "RightToLeft" | "LeftToRight" | "Up" | "Down" | "Thrust" | "Cross" (dua bilah menyilang) | "Shoot" | "Throw"

export type Archetype = {
	DisplayName: string,
	Kind: string, -- "Melee" | "Ranged"; harus cocok dengan isi Tiers senjatanya
	Hands: number, -- tangan yang memegang satu senjata yang sama (Twin Blades = 1 per bilah)
	Paired: boolean?, -- satu senjata di tiap tangan
	Swings: { string }, -- urutan pukulan biasa sebelum mengulang dari awal
}

local archetypes: { [string]: Archetype } = {
	Blade = { DisplayName = "Blade", Kind = "Melee", Hands = 1, Swings = { "RightToLeft", "LeftToRight", "Up" } },
	Heavy = { DisplayName = "Heavy", Kind = "Melee", Hands = 2, Swings = { "RightToLeft", "LeftToRight", "Down" } },
	Spear = { DisplayName = "Spear", Kind = "Melee", Hands = 2, Swings = { "Thrust", "LeftToRight", "Thrust" } },
	TwinBlades = {
		DisplayName = "Twin Blades",
		Kind = "Melee",
		Hands = 1,
		Paired = true,
		Swings = { "RightToLeft", "LeftToRight", "Cross" },
	},
	Pistol = { DisplayName = "Pistol", Kind = "Ranged", Hands = 1, Swings = { "Shoot" } },
	LongGun = { DisplayName = "Long Gun", Kind = "Ranged", Hands = 2, Swings = { "Shoot" } },
	Bow = { DisplayName = "Bow", Kind = "Ranged", Hands = 2, Swings = { "Shoot" } },
	Thrown = { DisplayName = "Thrown", Kind = "Ranged", Hands = 1, Swings = { "Throw" } },
}

return archetypes
