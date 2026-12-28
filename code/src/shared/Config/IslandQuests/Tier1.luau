--!strict
-- Quest keenam pulau Tipe 1 (alur: Server/Quests/Guarded). Kelompok "Beacon" wajib kalah; kelompok lain tidak.
-- Jumlah & jenis musuh: keputusan user 2026-12-24 (vault Content_Lists/World_and_Enemies 2).

local function island(defeat: string, groups: { [string]: { [string]: string } })
	return {
		Module = "Guarded",
		CrewExtra = "Beacon",
		Groups = groups,
		Guards = {},
		Text = {
			Defeat = defeat,
			LightBeacon = "Light the Beacon",
			Cleared = "The Beacon Is Yours!",
		},
	}
end

return {
	T1_Palms = island("Defeat the raiders at the Beacon", {
		Beacon = { E01 = "Marauder", E02 = "Marauder", E03 = "Pirate", E04 = "Pirate", E05 = "Pirate" },
		HiddenCove = { E06 = "Pirate", E07 = "Pirate" },
	}),
	T1_AmberMeadow = island("Defeat the Drowned at the Beacon", {
		Beacon = {
			E01 = "Drowned",
			E02 = "Drowned",
			E03 = "Drowned",
			E04 = "Drowned",
			E05 = "Drowned",
			E06 = "Drowned",
		},
	}),
	T1_MossyHollow = island("Defeat the skeletons at the Beacon", {
		Beacon = {
			E01 = "Skeleton",
			E02 = "Skeleton",
			E03 = "Skeleton",
			E04 = "Skeleton",
			E05 = "Skeleton",
			E06 = "Skeleton",
		},
		HollowLog = { E07 = "Skeleton", E08 = "Skeleton" },
	}),
	T1_MistyPines = island("Defeat the raiders on the summit", {
		Beacon = {
			E01 = "Pirate",
			E02 = "Pirate",
			E03 = "Pirate",
			E04 = "Pirate",
			E05 = "Pirate",
			E06 = "Pirate",
		},
		Path = { E07 = "Pirate", E08 = "Pirate" },
	}),
	T1_OldCampsite = island("Defeat the raiders at the Beacon", {
		Beacon = {
			E01 = "Marauder",
			E02 = "Pirate",
			E03 = "Pirate",
			E04 = "Pirate",
			E05 = "Pirate",
			E06 = "Pirate",
		},
		BigTent = { E07 = "Pirate" },
	}),
	T1_VerdantGorge = island("Defeat the Drowned at the Beacon", {
		Beacon = {
			E01 = "BarnacledDrowned",
			E02 = "BarnacledDrowned",
			E03 = "Drowned",
			E04 = "Drowned",
			E05 = "Drowned",
			E06 = "Drowned",
		},
	}),
}
