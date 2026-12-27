--!strict
-- Tampilan layout Fortress. Balok & letaknya ada di Plans/FortressPlan (diedit user di Workspace.Design).
-- Modelnya dibuat 1:1 dari balok itu oleh assets/models/source/fortress.py: setelah balok berubah, jalankan lagi skrip
-- itu & pasang ulang (generators/Fortress.luau).
-- Denah (laut = Y -4): dermaga di -Z; pantai mengelilingi kastil 128 x 132. Semua teras di tengah: halaman + Beacon (Y 0)
--   -> teras 2 (Y 12) -> teras 3 (Y 22) -> atap benteng utama (Y 36). Jalan di atas tembok luar: Y 16.
-- Semua jalan masuk lewat gerbang (FortGatesConfig).
-- Balok wajib padat sampai ke tanah: tidak boleh ada rongga yang tidak bisa dimasuki (NPC bisa terjebak di sana).

local Plan = require(script.Parent.Plans.FortressPlan)

return {
	-- Abu-abu berbeda terang supaya bentuk terbaca tanpa warna & tekstur.
	Tones = {
		Wall = Color3.fromRGB(150, 150, 150),
		Walk = Color3.fromRGB(172, 172, 172),
		Edge = Color3.fromRGB(118, 118, 118),
		Pad = Color3.fromRGB(200, 200, 200),
		Beach = Color3.fromRGB(216, 212, 200),
		Rock = Color3.fromRGB(98, 100, 102),
		Trunk = Color3.fromRGB(138, 98, 62),
	} :: { [string]: Color3 },
	-- Setelah model Fortress terpasang: balok menjadi kolisi tak terlihat + inti yang lebih kecil di dalam mesh.
	Core = {
		Color = Color3.fromRGB(88, 94, 88), -- sewarna tekstur temboknya
		Inset = 0.2, -- inti yang terlihat dikecilkan sejauh ini di tiap sisi, supaya tidak pernah sebidang dengan mesh
		MinSize = 1, -- balok yang lebih tipis dari ini tidak diberi inti
		RampDrop = 1.2, -- inti tanjakan diturunkan sejauh ini supaya tidak menembus undakan
		-- Mesh-nya tidak membungkus balok ini. Balok Corner juga selalu tanpa inti.
		Hidden = {
			Barricade = true,
			Flag = true,
			FlagPole = true,
			Pier = true,
			PierPost = true,
			Rock = true,
			TreeTrunk = true, -- kolisi batang pohon di luar tembok
			SmallPalmTrunk = true,
		} :: { [string]: boolean },
	},

	LabelHeight = 6.5, -- tinggi tulisan di atas blok (melewati atapnya)
	LabelDistance = 130, -- jarak pandang tulisan

	Blocks = Plan.Blocks,
}
