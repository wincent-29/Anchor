--!strict
-- Suara dunia (Audio API): pemancar di sebuah Part / Attachment + pemutar yang tersambung ke sana.
-- Pendengarnya (AudioListener di kamera) dibuat BeaconController.

local SpatialAudio = {}

-- `range` = jarak (studs) sampai suaranya hilang.
function SpatialAudio.speaker(parent: Instance, range: number): AudioEmitter
	local speaker = Instance.new("AudioEmitter")
	speaker:SetDistanceAttenuation({ [0] = 1, [range * 0.25] = 0.6, [range] = 0 })
	speaker.Parent = parent
	return speaker
end

function SpatialAudio.sound(cue: { Asset: string, Volume: number }, speaker: AudioEmitter): AudioPlayer
	local player = Instance.new("AudioPlayer")
	player.Asset = cue.Asset
	player.Volume = cue.Volume
	player.Parent = speaker.Parent
	local link = Instance.new("Wire")
	link.SourceInstance = player
	link.TargetInstance = speaker
	link.Parent = speaker
	return player
end

-- Putar dari awal dengan nada sedikit acak, supaya bunyi berulang tidak terasa sama. `speed` = nada dasar (bawaan 1).
function SpatialAudio.play(player: AudioPlayer, pitchVariation: number, speed: number?)
	player.PlaybackSpeed = (speed or 1) * (1 + (math.random() * 2 - 1) * pitchVariation)
	player.TimePosition = 0
	player:Play()
end

return SpatialAudio
