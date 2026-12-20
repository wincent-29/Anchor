--!strict
-- Memainkan satu jurus di klien: animasi karakter, suara, dan garis waktu efeknya. Dipicu siaran server, jadi sama di semua layar.

local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Fx = require(script.Parent.Fx)
local MagicConfig = require(ReplicatedStorage.MagicLab.MagicConfig)
local SpatialAudio = require(script.Parent.SpatialAudio)
local Timeline = require(script.Parent.Timeline)

local LINGER = 3 -- efek sisa (asap, puing) dibiarkan selesai sebelum folder dihapus
local SOUND_HEIGHT = 4
local WARM_UP = 6

local Caster = {}
local moves: { [string]: (any) -> () } = {}
local tracks: { [Animator]: { [string]: AnimationTrack } } = setmetatable({}, { __mode = "k" }) :: any

local function trackFor(animator: Animator, name: string, id: string): AnimationTrack
	local list = tracks[animator] or {}
	tracks[animator] = list
	if not list[name] then
		local animation = Instance.new("Animation")
		animation.AnimationId = id
		list[name] = animator:LoadAnimation(animation)
		list[name].Priority = Enum.AnimationPriority.Action4
	end
	return list[name]
end

-- Muat semua tekstur, animasi, dan suara di awal supaya jurus pertama tidak kosong.
function Caster.preload()
	local items: { any } = {}
	for _, name in MagicConfig.Order do
		local move = (MagicConfig.Moves :: any)[name]
		moves[name] = require(script.Parent.Moves:FindFirstChild(name)) :: any
		local animation = Instance.new("Animation")
		animation.AnimationId = move.Animation
		local sound = Instance.new("AudioPlayer")
		sound.Asset = move.Sound
		table.insert(items, animation)
		table.insert(items, sound)
	end
	for _, texture in MagicConfig.Texture :: { [string]: string } do
		local image = Instance.new("ImageLabel")
		image.Image = texture
		table.insert(items, image)
	end
	task.spawn(ContentProvider.PreloadAsync, ContentProvider, items)
	local folder = Instance.new("Folder")
	folder.Name = "MagicWarmUp"
	folder.Parent = Workspace
	local camera = Workspace.CurrentCamera.CFrame
	Fx.warmUp(folder, camera.Position + camera.LookVector * 12)
	task.delay(WARM_UP, folder.Destroy, folder)
end

function Caster.play(player: Player, name: string, origin: Vector3, target: Vector3, direction: Vector3)
	local move = (MagicConfig.Moves :: any)[name]
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not move or not character or not root or not humanoid then
		return
	end
	local own = player == Players.LocalPlayer
	local folder = Instance.new("Folder")
	folder.Name = `Magic{name}`
	folder.Parent = Workspace

	local timeline = Timeline.new()
	if own then -- kunci gerak & hadapkan ke sasaran selama jurus
		local speed, jump = humanoid.WalkSpeed, humanoid.JumpHeight
		humanoid.WalkSpeed, humanoid.JumpHeight, humanoid.AutoRotate = 0, 0, false
		root.CFrame = CFrame.lookAlong(root.Position, direction)
		timeline:onFinish(function()
			humanoid.WalkSpeed, humanoid.JumpHeight, humanoid.AutoRotate = speed, jump, true
		end)
	end
	local tool = character:FindFirstChildOfClass("Tool")
	local crystal = tool and tool:FindFirstChild("Crystal") :: BasePart?

	moves[name]({
		Timeline = timeline,
		Folder = folder,
		Beat = move.Beat,
		Move = move,
		Texture = MagicConfig.Texture,
		Own = own,
		Root = root,
		Origin = origin,
		Target = target,
		Direction = direction,
		Tip = function(): Vector3
			return if crystal then crystal.Position else root.Position + Vector3.yAxis * SOUND_HEIGHT
		end,
		CameraFrame = function(): CFrame
			return Workspace.CurrentCamera.CFrame
		end,
	})

	-- Suara diputar dari antara pemain dan sasaran supaya dua-duanya terdengar jelas
	local speakerPart = Fx.point(folder, origin:Lerp(target, 0.5) + Vector3.yAxis * SOUND_HEIGHT)
	local speaker = SpatialAudio.speaker(speakerPart, MagicConfig.SoundRange)
	SpatialAudio.sound({ Asset = move.Sound, Volume = MagicConfig.SoundVolume }, speaker):Play()
	local animator = humanoid:FindFirstChildOfClass("Animator")
	if animator and own then -- pemain lain menerima animasinya lewat replikasi Animator
		trackFor(animator, name, move.Animation):Play(0.05)
	end
	timeline:play(move.Beat.End)
	task.delay(move.Beat.End + LINGER, folder.Destroy, folder)
end

return Caster
