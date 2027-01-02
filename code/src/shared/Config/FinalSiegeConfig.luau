--!strict
-- Konfigurasi Final Siege: gelombang armada The Fog (Skeleton & Drowned) + pendaratan musuh darat ke Fortress.
-- Angka kesulitan ada di Balancing/FinalSiege; berkas ini menyimpan tata letak kemunculan & teknisnya.

local Balancing = require(script.Parent.Balancing.FinalSiege)

export type Group = Balancing.Group
export type WaveSpec = Balancing.WaveSpec

return {
	FinalBeaconWeakening = Balancing.FinalBeaconWeakening,
	WarningSeconds = Balancing.WarningSeconds,
	WaveDelaySeconds = Balancing.WaveDelaySeconds,
	Modes = Balancing.Modes,

	UpdateInterval = 0.5, -- dtk antar pengecekan fase & sisa musuh
	ShipSpawn = {
		-- Jarak dari pusat Fortress (studs); dicoba berurutan di 12 arah melingkar.
		Distances = { 300, 360, 420 },
		AngleCount = 12,
		ShipSpacing = 95, -- jarak minimum antar kapal siege saat muncul (studs)
	},
	LandSpawn = {
		Distance = 88, -- jarak dari pusat Fortress ke garis pantai (sama seperti BeachRaid)
		Spread = 6, -- jarak antar musuh sejajar garis pantai (studs)
		RowSpacing = 5, -- jarak antar baris bila pasukan banyak
		PerRow = 5, -- maksimal musuh per baris di satu sisi pantai
		StaggerSeconds = 0.35, -- jeda ringan antar musuh agar tidak muncul serentak dalam 1 frame
	},
	Highlight = {
		FillColor = Color3.fromRGB(120, 230, 195),
		OutlineColor = Color3.fromRGB(190, 255, 235),
		FillTransparency = 0.78,
		OutlineTransparency = 0.15,
	},
}
