--!strict
-- Angka & teks quest pulau, satu berkas per tipe untuk Tipe 1 (Tier1) dan satu per pulau untuk Tipe 2 & 3. Mesinnya: Services/IslandQuestService +
-- Quests/QuestContext; alurnya: satu modul per pulau di Server/Quests. Pulau yang terdaftar di `Islands` memakai susunan musuh `Groups`
-- di sini, bukan IslandContentConfig. Semua angka *(AI)*, belum dinilai user.

-- Kelompok musuh: { [nama titik Enemy di Plan] = EnemyId }. Baru muncul setelah alurnya memanggil ctx:Release(nama).
export type Group = { [string]: string }
export type Guard = { Name: string, Spot: string } -- Spot = titik Guard di Plan
export type IslandQuest = {
	Module: string, -- nama ModuleScript di Server/Quests
	Groups: { [string]: Group },
	Guards: { [string]: Guard }, -- berkunci GuardId
	CrewExtra: string?, -- kelompok yang musuhnya bertambah menurut ukuran kru (Balancing/Modes.CrewScaling: EnemyCount)
	Reward: { ToolId: string }?, -- senjata legendary (tier 3), satu per pulau; hanya Tipe 3
	Text: { [string]: any }, -- teks pemain, bahasa Inggris
	[string]: any, -- angka khusus pulau itu
}

local Tier1 = require(script.Tier1) :: any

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
		Pickup = { -- cahaya & kilau tiap benda yang bisa diambil
			Color = Color3.fromRGB(255, 226, 150),
			Range = 12,
			Brightness = 1.2,
			SparkleRate = 5,
			LabelHeight = 2.6,
			LabelDistance = 80,
		},
		ExtraSpacing = 3.5, -- musuh tambahan kru besar berdiri sejauh ini dari titik aslinya (studs)
		GuardLeave = { Wave = 1, Fade = 0.6 }, -- guard yang ikut: jeda, lalu memudar (detik)
	},
	-- Tempat guard yang sudah ikut berdiri di Fortress, relatif pusat permukaannya (Y = tinggi lantai).
	FortGuards = {
		Posts = {
			Vector3.new(-8, 0, -62),
			Vector3.new(8, 0, -62),
			Vector3.new(-16, 0, -62),
			Vector3.new(16, 0, -62),
			Vector3.new(-24, 0, -62),
			Vector3.new(24, 0, -62),
			Vector3.new(-36, 0, -58),
			Vector3.new(36, 0, -58),
			Vector3.new(-12, 0, -58),
			Vector3.new(12, 0, -58),
			Vector3.new(-20, 0, -58),
			Vector3.new(20, 0, -58),
			Vector3.new(-28, 0, -58),
			Vector3.new(28, 0, -58),
		},
	},
	-- Tiga misi Beacon Tipe 2, tiap misi dipakai dua pulau. Alurnya: Server/Quests/<Nama misi>. Angka *(AI)*.
	Missions = require(script.Missions) :: any,
	Islands = {
		T1_Palms = Tier1.T1_Palms,
		T1_AmberMeadow = Tier1.T1_AmberMeadow,
		T1_MossyHollow = Tier1.T1_MossyHollow,
		T1_MistyPines = Tier1.T1_MistyPines,
		T1_OldCampsite = Tier1.T1_OldCampsite,
		T1_VerdantGorge = Tier1.T1_VerdantGorge,
		T2_Outpost = require(script.RaiderOutpost) :: any,
		T2_SmugglersDen = require(script.SmugglersDen) :: any,
		T2_ShipbreakerYard = require(script.ShipbreakerYard) :: any,
		T2_Harbor = require(script.AbandonedHarbor) :: any,
		T2_Lighthouse = require(script.LighthousePoint) :: any,
		T2_SailorsRest = require(script.SailorsRest) :: any,
		T3_TimberfallChute = require(script.TimberfallChute) :: any,
		T3_FloodgateValley = require(script.FloodgateValley) :: any,
		T3_PinewatchFort = require(script.PinewatchFort) :: any,
	} :: { [string]: IslandQuest },
}
