--!strict
-- Rasa saat pukulan masuk & saat pihak kita terluka (vault Architecture/Combat_Feel_Rules 2.2). Dipakai Client/Controllers/
-- HitFeedbackController. Tidak memengaruhi damage atau posisi. Angka awal *(AI)*.
-- Kekuatan tiap gerak dipilih di Config/Moves/<Tool>.Effects.Feel (atau ToolSkillsConfig.<Skill>.Feel); tool tanpa Feel
-- memakai efek lamanya.

export type Cue = { Asset: string, Volume: number }
export type Feel = {
	Pause: number, -- dtk musuh membeku
	Hold: number, -- dtk badan penyerang membeku (hanya di layarnya sendiri)
	Shake: { Studs: number, Seconds: number }?, -- kamera penyerang
	Rattle: number, -- studs badan musuh bergetar
	Star: number, -- ukuran bintang (studs)
	Debris: number, -- jumlah serpihan
	Puff: boolean, -- debu / percik tambahan
}
export type Material = {
	Texture: string,
	Sheet: boolean, -- lembar 2x2: tiap serpihan memilih satu gambar acak
	Colors: { Color3 }, -- serpihan memakai rentang antara dua warna ini
	Size: number,
	Gravity: number,
	Speed: number,
	Life: number,
	Extra: { Texture: string, Color: Color3, Size: number, Count: number, Drag: number, Transparency: number },
	Sounds: { Cue },
}

local function cues(volume: number, ids: { number }): { Cue }
	local list = {}
	for _, id in ids do
		table.insert(list, { Asset = `rbxassetid://{id}`, Volume = volume })
	end
	return list
end

local SMOKE = "rbxasset://textures/particles/smoke_main.dds"

return {
	Feels = {
		Light = { Pause = 0, Hold = 0, Rattle = 0.12, Star = 2.2, Debris = 7, Puff = false },
		Finisher = {
			Pause = 0.05,
			Hold = 0.05,
			Shake = { Studs = 0.1, Seconds = 0.14 },
			Rattle = 0.2,
			Star = 3,
			Debris = 10,
			Puff = true,
		},
		Skill = {
			Pause = 0.08,
			Hold = 0.08,
			Shake = { Studs = 0.22, Seconds = 0.22 },
			Rattle = 0.26,
			Star = 3.8,
			Debris = 12,
			Puff = true,
		},
		-- Menembus banyak musuh sambil melesat (Slash Dash): badan penyerang tidak ditahan, getarnya dari ToolSkills.Camera.
		Dash = { Pause = 0.08, Hold = 0, Rattle = 0.26, Star = 3.4, Debris = 8, Puff = true },
	} :: { [string]: Feel },
	-- Musuh kalah: menggantikan bagian ini dari Feel pukulannya (yang lebih besar yang dipakai).
	Kill = { Hold = 0.06, Shake = { Studs = 0.12, Seconds = 0.16 }, Star = 3.4, Debris = 12 },
	KillSound = cues(0.9, { 83709159942654 }),

	RattleSeconds = 0.16,
	RattleFrequency = 14, -- bolak-balik per dtk
	HeavyLevel = 3, -- musuh tingkat ini ke atas hanya bergetar, tidak memutar klip Hit
	HeavyRattle = 0.12, -- getarnya untuk senjata yang belum punya Feel (studs)
	HeavyPitch = 0.86, -- suara bahan musuh berat lebih rendah
	HoldRelease = 0.05, -- dtk pose yang ditahan membaur kembali

	-- Kilat seluruh badan. Putih-jingga = musuh kena, merah = pihak kita terluka.
	Flash = {
		Enemy = { From = Color3.fromRGB(255, 246, 226), To = Color3.fromRGB(255, 138, 46), Fill = 0.35, Seconds = 0.15 },
		Ally = { From = Color3.fromRGB(255, 96, 78), To = Color3.fromRGB(206, 30, 24), Fill = 0.55, Seconds = 0.22 },
		Self = { From = Color3.fromRGB(255, 96, 78), To = Color3.fromRGB(206, 30, 24), Fill = 0.6, Seconds = 0.2 },
		Max = 6, -- badan yang menyala bersamaan
		MaxDistance = 120, -- studs dari kamera
	},

	Star = {
		Texture = "rbxassetid://134342821457577",
		Color = Color3.fromRGB(255, 238, 208),
		Edge = Color3.fromRGB(255, 176, 84),
		Life = 0.14,
		Emission = 0.6,
		Light = Color3.fromRGB(255, 206, 140),
	},
	Range = 60, -- jarak suara kena (studs)
	Pitch = 0.08,
	OthersVolume = 0.6, -- pukulan kawan lebih pelan

	-- Per Species musuh (EnemiesConfig.Land).
	Materials = {
		Skeleton = {
			Texture = "rbxassetid://117408555852525",
			Sheet = true,
			Colors = { Color3.fromRGB(200, 188, 160), Color3.fromRGB(150, 138, 112) },
			Size = 0.38,
			Gravity = 52,
			Speed = 17,
			Life = 0.6,
			Extra = {
				Texture = SMOKE,
				Color = Color3.fromRGB(190, 182, 164),
				Size = 1.5,
				Count = 4,
				Drag = 5,
				Transparency = 0.55,
			},
			Sounds = cues(0.75, { 121042144103103, 120102813994782, 90241161375442 }),
		},
		Drowned = {
			Texture = "rbxassetid://72435754312125",
			Sheet = true,
			Colors = { Color3.fromRGB(74, 112, 60), Color3.fromRGB(38, 68, 42) },
			Size = 0.6,
			Gravity = 44,
			Speed = 14,
			Life = 0.65,
			Extra = {
				Texture = "rbxassetid://104909723036587",
				Color = Color3.fromRGB(206, 236, 244),
				Size = 0.5,
				Count = 7,
				Drag = 1,
				Transparency = 0.1,
			},
			Sounds = cues(0.8, { 95007989361513, 88137471048084, 129190918973762 }),
		},
		Pirate = {
			Texture = "rbxassetid://138508298367964",
			Sheet = true,
			Colors = { Color3.fromRGB(150, 128, 98), Color3.fromRGB(104, 78, 56) },
			Size = 0.42,
			Gravity = 26,
			Speed = 13,
			Life = 0.7,
			Extra = {
				Texture = SMOKE,
				Color = Color3.fromRGB(150, 134, 110),
				Size = 1.4,
				Count = 4,
				Drag = 5,
				Transparency = 0.55,
			},
			Sounds = cues(0.85, { 116956083446802, 119491177999895, 107936855382452 }),
		},
	} :: { [string]: Material },

	-- Musuh berzirah: percikan & denting logam sebagai tambahan bahannya.
	Armored = {
		ArmoredSkeleton = true,
		ArmoredSkeletonGunner = true,
		BoneWarden = true,
	} :: { [string]: boolean },
	Armor = { Sparks = 4, Sounds = cues(0.5, { 133340910834463, 85755817435976 }) },

	-- Pemain sendiri terluka: tepi layar memerah dari arah serangan.
	Hurt = {
		Color = Color3.fromRGB(196, 26, 18),
		Seconds = 0.55,
		Strength = { Min = 0.55, Max = 1 }, -- 0..1; yang terkuat di tepi yang menghadap penyerang
		FullDamage = 0.25, -- bagian MaxHealth yang memberi Strength.Max
		Spread = 0.25, -- tepi lain tetap memerah sebesar ini
		Shake = { Studs = 0.14, Seconds = 0.2 },
		Sounds = cues(0.9, { 94137225901218, 101221427667403 }),
	},
	AllySounds = cues(0.45, { 124270414521727 }),
	BarPop = 1.25, -- bar HP guard membesar sesaat
}
