--!strict
-- DI MANA isi tiap prefab pulau boleh muncul (jumlahnya: IslandContentConfig). Titik awal *(AI)*, silakan diubah.
-- Tiap titik = { X, Z } dalam studs dari pusat pulau, ikut berputar bersama pulaunya.
--   Tool      = tempat tool DAN Treasure Map (satu kolam titik yang sama; sisanya zonk).
--   Container = tempat barrel, crate, dan pohon buah.
--   Mark      = tempat tanda X.
--   Merchant  = tempat merchant pulau (hanya prefab yang bisa didatangi merchant).
--   Enemy     = tempat musuh darat muncul.
--   Guard     = tempat NPC yang bisa diajak (belum ada kodenya, baru tiang di showcase).
--   FogSpawn  = tempat musuh misi Beacon keluar dari kabut (belum ada kodenya, baru tiang di showcase).
--
-- Cara termudah mengubahnya (Studio): Play -> panel DEV (F2) -> bagian SPAWN POINTS. Tampilkan titik, tambah /
-- hapus di tempat kamu berdiri, acak ulang isinya, lalu "Print Layout" dan tempel hasilnya dari Output ke sini.
--
-- Prefab final: bila model pulau punya Attachment "ToolSpot", "ContainerSpot", "MarkSpot", "MerchantSpot", atau
-- "EnemySpot",
-- Attachment itu yang dipakai untuk jenis tersebut dan daftar di sini diabaikan.

local IslandPlans = require(script.Parent.IslandPlansConfig)

export type Spot = { number }
export type Layout = { [string]: { Spot } }

-- Pulau yang punya layout (IslandPlansConfig): titiknya ikut penanda di Workspace.Design, urut menurut nama.
local function fromPlan(plan: any): Layout
	local layout: Layout = {}
	for _, kind in { "Tool", "Container", "Mark", "Enemy", "Guard", "FogSpawn" } do
		local ids = {}
		for id in plan[kind] or {} do -- Guard & FogSpawn hanya ada di pulau Tipe 2 ke atas
			table.insert(ids, id)
		end
		table.sort(ids)
		layout[kind] = {}
		for _, id in ids do
			local position = plan[kind][id].Position
			table.insert(layout[kind], { position.X, position.Z, position.Y }) -- Y = lantainya: wajib untuk titik di bawah atap
		end
	end
	return layout
end

local layouts: { [string]: Layout } = {
	T1_Cove = { -- tidak diundi lagi; titiknya masih dipakai pulau cerita (akhir file)
		Tool = {
			{ -7, 0 },
			{ 26, -21 },
			{ 15, 3 },
			{ -27, 18 },
			{ -25, -21 },
		},
		Container = {
			{ 12, -21 },
			{ -4, 21 },
			{ 24, -4 },
			{ -26, -1 },
			{ 7, -5 },
			{ -15, 11 },
			{ 3, 10 },
			{ -19, -11 },
			{ 26, 9 },
			{ 15, -11 },
		},
		Mark = {
			{ -7, -17 },
			{ 26, 22 },
			{ -15, 22 },
		},
		Enemy = {
			{ 4, -15 },
			{ 6, 20 },
			{ -24, 9 },
			{ 26, -12 },
		},
	},
	T1_Reef = {
		Tool = {
			{ 10, -7 },
			{ -10, 32 },
			{ -21, -31 },
			{ 19, 31 },
			{ -22, 12 },
		},
		Container = {
			{ -21, 28 },
			{ -12, -2 },
			{ 2, 30 },
			{ -1, -28 },
			{ -6, -15 },
			{ 4, 4 },
			{ 19, 2 },
			{ 20, -15 },
			{ 6, -18 },
			{ 5, 20 },
		},
		Mark = {
			{ -5, 14 },
			{ 20, -28 },
			{ -21, -15 },
		},
		Enemy = {
			{ -14, -23 },
			{ -13, 21 },
			{ 10, -29 },
			{ -21, 0 },
		},
	},
	C3_TradersRest = { -- pulau cerita kecil; titiknya dulu milik T2_Outpost versi balok polos
		Tool = {
			{ -46, -16 },
			{ 42, 15 },
			{ 12, -32 },
			{ -28, 38 },
			{ 45, -23 },
			{ 10, 39 },
			{ -17, -1 },
		},
		Container = {
			{ -46, -38 },
			{ -7, -38 },
			{ -10, 37 },
			{ 41, -5 },
			{ -47, 7 },
			{ 12, -9 },
			{ -27, -24 },
			{ 0, 14 },
			{ -31, 20 },
			{ 24, 5 },
			{ -3, -20 },
			{ 26, -19 },
			{ -32, -8 },
			{ 28, 39 },
			{ -13, 21 },
		},
		Mark = {
			{ 47, 37 },
			{ -27, -39 },
			{ -45, 39 },
			{ 36, -39 },
		},
		Enemy = {
			{ 0, -1 },
			{ 11, 25 },
			{ -32, 7 },
			{ -16, -30 },
			{ 25, -31 },
			{ 26, -6 },
		},
	},
	T2_Ruins = {
		Tool = {
			{ 11, 43 },
			{ -6, -49 },
			{ -34, 22 },
			{ 17, 1 },
			{ 38, -32 },
			{ -13, -4 },
			{ -39, -27 },
		},
		Container = {
			{ -37, 42 },
			{ 1, -19 },
			{ -39, -1 },
			{ 38, -15 },
			{ -4, 48 },
			{ -13, 17 },
			{ 28, 48 },
			{ -24, -23 },
			{ 16, -36 },
			{ 2, 30 },
			{ 20, -18 },
			{ -16, 35 },
			{ 36, 9 },
			{ -22, -44 },
			{ -1, -35 },
		},
		Mark = {
			{ 3, 10 },
			{ 38, -49 },
			{ -39, -44 },
			{ 38, 34 },
		},
		Enemy = {
			{ 4, -5 },
			{ -23, 48 },
			{ 24, -48 },
			{ -24, 7 },
			{ -28, -34 },
			{ 38, 22 },
		},
	},
	T2_Harbor = {
		Tool = {
			{ 15, -41 },
			{ 3, 42 },
			{ -51, -38 },
			{ -52, 41 },
			{ 52, 15 },
			{ 14, 1 },
			{ -46, 3 },
		},
		Container = {
			{ -4, -17 },
			{ -13, 29 },
			{ 45, -4 },
			{ -34, -19 },
			{ 30, -20 },
			{ -36, 23 },
			{ -31, 41 },
			{ 51, -22 },
			{ -5, -39 },
			{ 5, 17 },
			{ 13, -20 },
			{ 31, 7 },
			{ -51, -13 },
			{ 36, 40 },
			{ -19, -24 },
		},
		Mark = {
			{ -15, 5 },
			{ 52, 34 },
			{ 44, -41 },
			{ -23, -41 },
		},
		Enemy = {
			{ -22, -10 },
			{ -51, 27 },
			{ 17, 39 },
			{ 31, -37 },
			{ 25, -7 },
			{ -21, 19 },
		},
	},
	T3_Village = {
		Tool = {
			{ 28, 16 },
			{ -67, 14 },
			{ 3, -55 },
			{ 64, -40 },
			{ -36, 57 },
			{ 66, 53 },
			{ -51, -33 },
			{ 10, 55 },
			{ -10, -16 },
		},
		Container = {
			{ 63, -7 },
			{ -16, 35 },
			{ -58, -9 },
			{ 27, -22 },
			{ -28, -47 },
			{ -42, 18 },
			{ 60, 23 },
			{ 40, 4 },
			{ -17, 10 },
			{ -34, -11 },
			{ 39, 55 },
			{ 48, -22 },
			{ 6, 30 },
			{ 3, -34 },
			{ 9, -13 },
			{ -15, 55 },
			{ -29, -30 },
			{ -66, -26 },
			{ -54, 53 },
			{ 42, -40 },
			{ -32, 41 },
		},
		Mark = {
			{ 51, 42 },
			{ -59, -56 },
			{ -48, 37 },
			{ 25, -49 },
			{ 8, 8 },
		},
		Merchant = {
			{ -66, 41 },
			{ 45, -57 },
		},
		Enemy = {
			{ 24, -1 },
			{ 65, -23 },
			{ -13, -52 },
			{ -3, 44 },
			{ -37, 4 },
			{ -66, -42 },
			{ 61, -56 },
			{ 56, 8 },
			{ 28, 45 },
		},
	},
	T3_Temple = {
		Tool = {
			{ 15, 7 },
			{ -58, -7 },
			{ -4, -65 },
			{ 59, 41 },
			{ -33, 67 },
			{ 44, -66 },
			{ 59, -14 },
			{ 8, 45 },
			{ -23, 23 },
		},
		Container = {
			{ -37, 3 },
			{ 15, -19 },
			{ -11, 66 },
			{ -24, -32 },
			{ -35, 41 },
			{ -57, -29 },
			{ 39, 6 },
			{ 26, 64 },
			{ -56, 23 },
			{ 14, -46 },
			{ -11, -9 },
			{ -31, -62 },
			{ -56, 44 },
			{ 37, -15 },
			{ -3, -31 },
			{ -13, 45 },
			{ 25, -61 },
			{ 17, 26 },
			{ -33, -16 },
			{ 43, 53 },
			{ 31, -33 },
		},
		Mark = {
			{ 47, -40 },
			{ -59, 66 },
			{ -49, -47 },
			{ 58, 66 },
			{ -2, 24 },
		},
		Merchant = {
			{ 57, 19 },
			{ -56, -63 },
		},
		Enemy = {
			{ -12, -47 },
			{ 6, 62 },
			{ -8, 9 },
			{ -40, 18 },
			{ 36, -50 },
			{ 56, 4 },
			{ -46, 58 },
			{ -42, -30 },
			{ 24, -4 },
		},
	},
	T3_Volcano = {
		Tool = {
			{ 56, 38 },
			{ -32, -51 },
			{ -18, 35 },
			{ 48, -34 },
			{ -50, -9 },
			{ 17, 6 },
			{ 10, -59 },
			{ 7, 61 },
			{ 72, 2 },
		},
		Container = {
			{ -9, -20 },
			{ -64, 4 },
			{ 57, -10 },
			{ 72, 57 },
			{ 68, 22 },
			{ -57, -29 },
			{ -31, 3 },
			{ -36, 56 },
			{ 9, 30 },
			{ 37, -51 },
			{ 69, -34 },
			{ 39, 5 },
			{ -10, -43 },
			{ -31, -19 },
			{ -14, 57 },
			{ -45, 18 },
			{ 12, -14 },
			{ 8, -36 },
			{ 23, 52 },
			{ -50, -61 },
			{ -42, 35 },
		},
		Mark = {
			{ -5, 7 },
			{ -69, -60 },
			{ 61, -60 },
			{ -65, 61 },
			{ 45, 61 },
		},
		Merchant = {
			{ 27, -28 },
			{ -62, 33 },
		},
		Enemy = {
			{ -70, -17 },
			{ 51, 17 },
			{ -25, 19 },
			{ -17, -61 },
			{ -51, 49 },
			{ 0, 47 },
			{ -38, -34 },
			{ 37, -14 },
			{ 22, -43 },
		},
	},
	Final_Citadel = {
		Tool = {
			{ 5, 61 },
			{ 75, -74 },
			{ -70, -81 },
			{ -80, 34 },
			{ 81, 12 },
			{ 7, -27 },
			{ -52, -13 },
			{ 76, 79 },
			{ 6, -79 },
			{ 38, 6 },
			{ -37, 58 },
			{ -82, 65 },
		},
		Container = {
			{ -16, -17 },
			{ -16, 79 },
			{ -80, -3 },
			{ 78, -9 },
			{ -41, 30 },
			{ 32, -34 },
			{ 3, 30 },
			{ -53, -44 },
			{ 27, 78 },
			{ -29, -75 },
			{ 79, 33 },
			{ -8, -48 },
			{ 65, -42 },
			{ 40, -72 },
			{ 10, -1 },
			{ -78, -40 },
			{ 19, -55 },
			{ -62, 16 },
			{ 60, 17 },
			{ 54, -22 },
			{ -18, 40 },
			{ -61, 55 },
			{ -32, -34 },
			{ 68, 54 },
			{ 26, 29 },
			{ -51, -71 },
		},
		Mark = {
			{ 56, -60 },
			{ -53, 82 },
			{ -77, -61 },
			{ 50, 70 },
			{ -30, 6 },
		},
		Enemy = {
			{ -8, 12 },
			{ -35, -54 },
			{ 21, 48 },
			{ -75, -23 },
			{ 34, -13 },
			{ -34, 79 },
			{ -59, 37 },
			{ 79, -56 },
			{ 24, -80 },
			{ -74, 81 },
			{ 3, 81 },
			{ 64, 38 },
			{ -46, 2 },
		},
	},
}

-- Pulau Chained Island masih greybox: memakai titik pulau biasa yang ukurannya sama.
layouts.C2_SalvageCamp = layouts.T2_Harbor -- sebelum diganti Plan-nya: greybox ini masih seukuran titik lama
for prefabId, plan in IslandPlans.Plans do
	layouts[prefabId] = fromPlan(plan)
end

layouts.C1_NeedleRock = layouts.T1_Cove
layouts.C1_StarObservatory = layouts.T3_Temple
layouts.C1_LastBearing = layouts.T2_Ruins
layouts.C2_WreckShoals = layouts.T1_Reef
layouts.C2_BlackmastHold = layouts.T3_Village
layouts.C3_DecoyIsle = layouts.T1_Cove
layouts.C3_CrimsonBay = layouts.T3_Volcano

return layouts
