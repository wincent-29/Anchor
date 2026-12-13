--!strict
-- Suara UI 2D (hover, klik/buka, tutup) memakai Audio API: AudioPlayer -> Wire -> AudioDeviceOutput.
-- Klik, buka, dan tutup bisa diminta bersamaan dalam satu klik (mis. tombol baris menutup Logbook lalu membuka
-- modal), jadi permintaan ditampung dan hanya prioritas tertinggi yang berbunyi.
-- ID, volume, dan variasi nada diatur di Config/UiConfig (bagian Sound).

local SoundService = game:GetService("SoundService")

local Config = require(script.Parent.Parent.Config)

local SoundConfig = Config.Ui.Sound

export type Cue = "Hover" | "Click" | "Open" | "Close"

local PRIORITY: { [Cue]: number } = { Hover = 0, Click = 1, Close = 2, Open = 3 }

local UiSound = {}

local players: { [Cue]: AudioPlayer } = {}
local prepared = false
local pending: Cue? = nil
local random = Random.new()

-- Buat pemutar lebih awal supaya aset sudah termuat sebelum klik pertama.
function UiSound.prepare()
	if prepared then
		return
	end
	prepared = true

	local folder = Instance.new("Folder")
	folder.Name = "UiSound"
	local output = Instance.new("AudioDeviceOutput")
	output.Parent = folder
	for name, cue in SoundConfig.Cues do
		local player = Instance.new("AudioPlayer")
		player.Name = name
		player.Asset = cue.Asset
		player.Volume = cue.Volume
		player.Parent = folder
		local wire = Instance.new("Wire")
		wire.SourceInstance = player
		wire.TargetInstance = output
		wire.Parent = player
		players[name :: Cue] = player
	end
	folder.Parent = SoundService
end

local function emit(cue: Cue)
	local player = players[cue]
	if not player then
		return
	end
	local spread = SoundConfig.PitchSpread
	local pitch = (SoundConfig.Cues :: any)[cue].Pitch or 1
	player.PlaybackSpeed = pitch * random:NextNumber(1 - spread, 1 + spread)
	player.TimePosition = 0
	player:Play()
end

function UiSound.play(cue: Cue)
	UiSound.prepare()
	local current = pending
	if current then
		if PRIORITY[cue] > PRIORITY[current] then
			pending = cue
		end
		return
	end
	pending = cue
	task.defer(function()
		local chosen = pending
		pending = nil
		if chosen then
			emit(chosen)
		end
	end)
end

return UiSound
