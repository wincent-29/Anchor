--!strict
-- Rasa kamera & layar: getaran, sentakan FOV, kamera sinematik yang membingkai efek, kilat satu layar, dan suasana cahaya.

local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local MagicConfig = require(ReplicatedStorage.MagicLab.MagicConfig)

local SHAKE_REACH = 160 -- studs: di luar ini tidak terasa
local SHAKE_DECAY = 3.2 -- per detik
local MAX_SHAKE = 2.4
local BASE_FOV = 70
local WARM_UP = 6 -- detik: gambar satu layar dibiarkan hampir bening supaya teksturnya benar-benar termuat

local View = {}

local shake, fovKick = 0, 0
local frameOf: (() -> (Vector3, Vector3))? -- -> (posisi kamera, titik yang dilihat)
local frameWeight, frameTarget, frameSpeed = 0, 0, 1
local saved: CFrame? -- CFrame asli sebelum digetarkan; dikembalikan sebelum skrip kamera Roblox berjalan
local gui: ScreenGui
local plain: Frame
local images: { [string]: ImageLabel } = {}
local screenRun = 0

function View.shake(amount: number, position: Vector3?)
	local reach = 1
	if position then
		reach = math.clamp(1.15 - (Workspace.CurrentCamera.CFrame.Position - position).Magnitude / SHAKE_REACH, 0, 1)
	end
	shake = math.min(math.max(shake, amount * reach * MagicConfig.ShakeScale), MAX_SHAKE)
end

function View.kick(degrees: number)
	fovKick = degrees
end

-- Kamera sinematik: `frame` mengembalikan posisi kamera & titik yang dilihat; nil = kembali ke kamera pemain.
function View.cinematic(frame: (() -> (Vector3, Vector3))?, time: number)
	if frame then
		frameOf = frame
	end
	frameTarget = if frame then 1 else 0
	frameSpeed = 1 / time
end

-- Urutan gambar satu layar: { { "ImpactStar" | Color3, detik, transparansi? }, ... }.
function View.screen(frames: { { any } })
	if not MagicConfig.FullScreenFlash then
		return
	end
	screenRun += 1
	local run = screenRun
	task.spawn(function()
		for _, entry in frames do
			local content, time = entry[1], entry[2]
			plain.Visible = typeof(content) == "Color3"
			for name, image in images do
				image.Visible = name == content
				image.ImageTransparency, image.BackgroundTransparency = 0, 0
				image.Rotation = if name == "ImpactStar" then 0 else math.random(0, 3) * 90
			end
			if plain.Visible then
				plain.BackgroundColor3 = content
				plain.BackgroundTransparency = entry[3] or 0
			end
			task.wait(time)
			if run ~= screenRun then
				return
			end
		end
		plain.Visible = false
		for _, image in images do
			image.Visible = false
		end
	end)
end

-- Satu warna penuh yang memudar.
function View.flash(color: Color3, transparency: number, time: number)
	if not MagicConfig.FullScreenFlash then
		return
	end
	local flash = Instance.new("Frame")
	flash.Size = UDim2.fromScale(1, 1)
	flash.BorderSizePixel = 0
	flash.BackgroundColor3 = color
	flash.BackgroundTransparency = transparency
	flash.Parent = gui
	local tween = TweenService:Create(
		flash,
		TweenInfo.new(time, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ BackgroundTransparency = 1 }
	)
	tween.Completed:Once(function()
		flash:Destroy()
	end)
	tween:Play()
end

local moodBase: { [string]: any }?
local moodCount = 0
-- Gelapkan / warnai dunia sementara. `release` mengembalikannya.
function View.mood(goal: { [string]: any }, time: number): (number) -> ()
	moodBase = moodBase
		or {
			Brightness = Lighting.Brightness,
			Ambient = Lighting.Ambient,
			OutdoorAmbient = Lighting.OutdoorAmbient,
			ClockTime = Lighting.ClockTime,
			ExposureCompensation = Lighting.ExposureCompensation,
		}
	moodCount += 1
	local id = moodCount
	TweenService:Create(Lighting, TweenInfo.new(time), goal):Play()
	return function(release: number)
		if id == moodCount and moodBase then
			TweenService:Create(Lighting, TweenInfo.new(release), moodBase):Play()
		end
	end
end

function View.start()
	gui = Instance.new("ScreenGui")
	gui.Name = "MagicScreen"
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = 50
	gui.ResetOnSpawn = false
	plain = Instance.new("Frame")
	plain.Size = UDim2.fromScale(1, 1)
	plain.BorderSizePixel = 0
	plain.Visible = false
	plain.Parent = gui
	for _, name in { "ImpactStar", "ImpactInk", "ImpactRing" } do
		local image = Instance.new("ImageLabel")
		image.Name = name
		image.AnchorPoint = Vector2.new(0.5, 0.5)
		image.Position = UDim2.fromScale(0.5, 0.5)
		image.Size = UDim2.fromScale(1.5, 1.5) -- persegi, selalu lebih besar dari layar
		image.SizeConstraint = Enum.SizeConstraint.RelativeXX
		image.BackgroundColor3 = Color3.new(0, 0, 0)
		image.BorderSizePixel = 0
		image.Image = (MagicConfig.Texture :: any)[name]
		image.ImageTransparency, image.BackgroundTransparency = 0.99, 1
		image.Parent = gui
		images[name] = image
	end
	task.delay(WARM_UP, function()
		if screenRun == 0 then
			for _, image in images do
				image.Visible = false
			end
		end
	end)
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

	RunService:BindToRenderStep("MagicViewRestore", Enum.RenderPriority.Camera.Value - 1, function()
		if saved then
			Workspace.CurrentCamera.CFrame = saved
			saved = nil
		end
	end)
	RunService:BindToRenderStep("MagicView", Enum.RenderPriority.Camera.Value + 1, function(dt)
		local camera = Workspace.CurrentCamera
		frameWeight = math.clamp(frameWeight + math.sign(frameTarget - frameWeight) * frameSpeed * dt, 0, 1)
		if frameWeight <= 0 and shake <= 0.005 and math.abs(fovKick) < 0.05 then
			shake, fovKick = 0, 0
			camera.FieldOfView = BASE_FOV
			return
		end
		saved = camera.CFrame
		local result = camera.CFrame
		if frameWeight > 0 and frameOf then
			local position, focus = frameOf()
			local eased = frameWeight * frameWeight * (3 - 2 * frameWeight)
			result = result:Lerp(CFrame.lookAt(position, focus), eased)
		end
		local now = os.clock() * 22
		local function noise(seed: number): number
			return math.noise(now, seed, seed * 1.7) * shake
		end
		camera.CFrame = result
			* CFrame.new(noise(1), noise(2), 0)
			* CFrame.Angles(noise(3) * 0.035, noise(4) * 0.035, noise(5) * 0.06)
		camera.FieldOfView = BASE_FOV + fovKick
		shake = math.max(0, shake - shake * SHAKE_DECAY * dt - 0.05 * dt)
		fovKick *= math.exp(-5 * dt)
	end)
end

return View
