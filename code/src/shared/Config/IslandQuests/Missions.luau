--!strict
-- Tiga misi Beacon Tipe 2 (Server/Quests/<Nama misi>), tiap misi dipakai dua pulau. Semua angka *(AI)*, belum dinilai user.

-- Musuh misi yang keluar dari kabut (Server/Quests/FogSpawner).
local function fog(maxAlive: number, maxDistance: number, preyChance: number)
	return {
		Tick = 0.5, -- pemeriksaan (detik)
		Interval = 6, -- jeda antar musuh, 1 pemain (detik)
		IntervalPerPlayer = 0.85, -- jeda dikali ini tiap pemain tambahan
		MinInterval = 2.5,
		MaxAlive = maxAlive, -- hidup bersamaan, 1 pemain
		AlivePerPlayer = 1,
		PlayerDistance = 25, -- tidak pernah muncul lebih dekat dari ini dari pemain mana pun (studs)
		MaxDistance = maxDistance, -- titik kabut yang didahulukan: sedekat ini dari pusat perhatian (studs)
		PreyChance = preyChance, -- peluang musuh mengincar monolith, bukan pemain
		RiseSeconds = 1.5, -- kabut mengepul selama ini sebelum musuhnya keluar
		PuffSize = Vector3.new(6, 5, 6),
		PuffRate = 14,
	}
end

-- Barang yang dibawa (Server/Quests/QuestCarry).
local function carry(speed: number, distance: number, holdOffset: CFrame)
	return {
		Speed = speed, -- pengali kecepatan jalan
		HoldOffset = holdOffset, -- relatif badan pemain
		Distance = distance, -- jarak tombol mengangkat (studs)
		LeashDistance = 40, -- pembawanya lebih jauh dari ini dari tepi pulau = barang kembali (studs)
		IdleSeconds = 90, -- ditinggal selama ini tanpa pemain di dekatnya = barang kembali
		IdleDistance = 60,
	}
end

return {
	MissingGem = {
		Steps = 3,
		TakeHold = 1, -- detik menahan tombol
		PlaceHold = 1,
		Carry = carry(0.7, 9, CFrame.new(0, -1.2, -2)),
		Gem = { Size = 1.5, Range = 18, Brightness = 1.6, SparkleRate = 6 },
		Text = {
			Label = "Beacon Gem",
			Monolith = "Monolith",
			Find = "Take the Beacon Gem from the raiders",
			Take = "Take",
			Taken = "The Raiders Want It Back!",
			Carry = "Carry the Gem to the monolith",
			PickUp = "Pick the Beacon Gem back up",
			Inspect = "Inspect",
			Place = "Place the Gem",
			Hint = "The Beacon Gem is missing. The raiders have it.",
			Ready = "The Monolith Awakens!",
			LightBeacon = "Light the Beacon",
			Lit = "The Beacon Burns Again!",
		},
	},
	BrokenMonolith = {
		Steps = 3,
		Tick = 0.25,
		RestartHold = 2,
		ChargeSeconds = 90, -- lama bertahan sampai daya penuh (user: bertahan sampai penuh)
		Health = 300, -- HP monolith, 1 pemain
		StallLoss = 30, -- daya yang hilang saat HP-nya habis (dari 100)
		PauseDistance = 150, -- tidak ada pemain sedekat ini = dijeda (studs)
		Pads = 8, -- titik berdiri musuh di sekeliling monolith
		PadRadius = 8.5,
		PadHeight = 2.5,
		LabelHeight = 9,
		Fog = fog(4, 110, 0.5),
		Text = {
			Monolith = "Monolith",
			Prompt = "Restart",
			Restart = "Restart the broken monolith",
			Again = "Restart the monolith again",
			Defend = "Defend the monolith! Health %d%%",
			Paused = "Return to the monolith",
			Started = "They Are Coming Out of the Fog!",
			Stalled = "The Monolith Has Stalled!",
			Integrity = "Monolith %d%%",
			Ready = "The Monolith Is Charged!",
			LightBeacon = "Light the Beacon",
			Lit = "The Beacon Burns Again!",
		},
	},
	FlameCarrier = {
		Steps = 3,
		TakeHold = 1,
		LampHold = 1,
		Carry = carry(0.75, 9, CFrame.new(0.9, -1.6, -1.7)),
		Lantern = { -- bentuk pengganti & cahayanya
			StandHeight = 2,
			Size = Vector3.new(1, 2, 1),
			Range = 30,
			Brightness = 2,
			SparkleRate = 5,
		},
		Fog = fog(3, 90, 0),
		Text = {
			Label = "Eternal Flame",
			Monolith = "Monolith",
			Find = "Take the Eternal Flame from its shrine",
			Take = "Take",
			Taken = "The Fog Hunts the Flame!",
			Carry = "Carry the flame to the monolith",
			PickUp = "Pick the lantern back up",
			Inspect = "Inspect",
			LightLamp = "Light the Lamp",
			Hint = "Its lamp is cold. It needs the Eternal Flame.",
			Ready = "The Flame Is Home!",
			LightBeacon = "Light the Beacon",
			Lit = "The Beacon Burns Again!",
		},
	},
}
