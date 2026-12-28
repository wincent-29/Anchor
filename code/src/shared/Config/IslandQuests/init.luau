--!strict
-- Angka & teks quest pulau, satu berkas per pulau (berkunci PrefabId). Mesinnya: Services/IslandQuestService +
-- Quests/QuestContext; alurnya: satu modul per pulau di Server/Quests. Pulau yang terdaftar di `Islands` memakai susunan musuh `Groups`
-- di sini, bukan IslandContentConfig. Semua angka *(AI)*, belum dinilai user.

-- Kelompok musuh: { [nama titik Enemy di Plan] = EnemyId }. Baru muncul setelah alurnya memanggil ctx:Release(nama).
export type Group = { [string]: string }
export type Guard = { Name: string, Spot: string } -- Spot = titik Guard di Plan
export type IslandQuest = {
	Module: string, -- nama ModuleScript di Server/Quests
	Groups: { [string]: Group },
	Guards: { [string]: Guard }, -- berkunci GuardId
	Reward: { ToolId: string }, -- senjata legendary (tier 3), satu per pulau
	Text: { [string]: any }, -- teks pemain, bahasa Inggris
	[string]: any, -- angka khusus pulau itu
}

return {
	Shared = {
		ReleaseDistance = 200, -- kelompok yang sudah dilepas baru dibuat sedekat ini dari pemain (studs)
		SpawnInterval = 0.1, -- jeda antar musuh saat satu kelompok muncul (detik)
		TickInterval = 0.5, -- pemeriksaan kelompok musuh (detik)
		VisitDistance = 60, -- kartu quest & banner berlaku sejauh ini dari tepi pulau (studs)
		PromptDistance = 9, -- bawaan jarak tombol quest (studs)
		GuardPromptDistance = 8,
		SpeechSeconds = 5, -- balon ucapan NPC
		SpeechDistance = 70, -- terlihat sejauh ini (studs)
		GuardLeave = { Wave = 1, Fade = 0.6 }, -- guard yang ikut: jeda, lalu memudar (detik)
	},
	-- Tempat guard yang sudah ikut berdiri di Fortress, relatif pusat permukaannya (Y = tinggi lantai).
	FortGuards = {
		Posts = {
			Vector3.new(-8, 0, -62),
			Vector3.new(8, 0, -62),
			Vector3.new(-16, 0, -68),
			Vector3.new(16, 0, -68),
			Vector3.new(-24, 0, -62),
			Vector3.new(24, 0, -62),
		},
	},
	Islands = {
		T3_TimberfallChute = require(script.TimberfallChute) :: any,
		T3_FloodgateValley = require(script.FloodgateValley) :: any,
		T3_PinewatchFort = require(script.PinewatchFort) :: any,
	} :: { [string]: IslandQuest },
}
