--!strict
-- Matematika ombak Gerstner deterministik BERSAMA (Server + Klien).
-- Wajib dipanggil dengan time() yang tersinkron di Server Authority agar visual ombak klien
-- dan fisika apung kapal di server selalu cocok tanpa rollback.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)

local WaveConfig = Config.Waves
local SeaLevel = Config.World.SeaLevel

type PrecomputedWave = {
	DirX: number,
	DirZ: number,
	K: number,
	Omega: number,
	Amp: number,
	Horiz: number,
}

local precomputed: { PrecomputedWave } = {}
for _, wave in WaveConfig.Waves do
	local dir = wave.Direction
	local len = dir.Magnitude
	local dx = if len > 1e-4 then dir.X / len else 1
	local dz = if len > 1e-4 then dir.Y / len else 0
	local k = (2 * math.pi) / math.max(wave.Wavelength, 1)
	local omega = wave.Speed * k
	table.insert(precomputed, {
		DirX = dx,
		DirZ = dz,
		K = k,
		Omega = omega,
		Amp = wave.Amplitude,
		-- Pergeseran horizontal Gerstner (proporsional dengan steepness & amplitude, aman dari self-fold).
		Horiz = wave.Steepness * wave.Amplitude * 3.5,
	})
end

local WaveMath = {}

function WaveMath.getIntensity(): number
	local attr = Workspace:GetAttribute("WaveIntensity")
	if type(attr) == "number" and attr == attr then
		return math.clamp(attr, 0, WaveConfig.MaxIntensity)
	end
	return WaveConfig.DefaultIntensity
end

-- Mengembalikan pergeseran 3D (dx, dy, dz) sebagai 3 angka tanpa alokasi Vector3 (cepat untuk loop bone).
function WaveMath.getDisplacement(x: number, z: number, t: number, intensity: number?): (number, number, number)
	local mult = if intensity ~= nil then intensity else WaveMath.getIntensity()
	if mult <= 0 then
		return 0, 0, 0
	end
	local ox, oy, oz = 0, 0, 0
	for i = 1, #precomputed do
		local w = precomputed[i]
		local phase = w.K * (w.DirX * x + w.DirZ * z) - w.Omega * t
		local s = math.sin(phase)
		local c = math.cos(phase)
		local horiz = w.Horiz * mult * c
		ox += w.DirX * horiz
		oz += w.DirZ * horiz
		oy += w.Amp * mult * s
	end
	return ox, oy, oz
end

-- Tinggi permukaan air dunia (Y) pada koordinat (x, z) dengan 1 langkah koreksi horizontal Gerstner.
function WaveMath.getHeight(x: number, z: number, t: number, intensity: number?): number
	local mult = if intensity ~= nil then intensity else WaveMath.getIntensity()
	if mult <= 0 then
		return SeaLevel
	end
	local dx, _, dz = WaveMath.getDisplacement(x, z, t, mult)
	local _, dy, _ = WaveMath.getDisplacement(x - dx, z - dz, t, mult)
	return SeaLevel + dy
end

return WaveMath
