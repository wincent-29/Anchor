--!strict
-- Pulau yang sudah punya layout polos (Plans/<Nama>Plan, bisa digeser user di place design). Kunci = Id prefab.
-- Ukuran daratannya tetap di WorldConfig.Map.Prefabs. Titik isi pulau (Tool, Container, Mark, Enemy) ikut dari Plan ini.

local Tones = require(script.Parent.FortressLayoutConfig).Tones

local tones = table.clone(Tones)
tones.Trunk = Color3.fromRGB(138, 98, 62)
tones.Leaves = Color3.fromRGB(86, 156, 72)

return {
	Plans = {
		T1_Palms = require(script.Parent.Plans.ThreePalmsPlan),
	} :: { [string]: any },
	Tones = tones,
	NoCollide = { PalmLeaves = true } :: { [string]: boolean }, -- hanya tampilan
}
