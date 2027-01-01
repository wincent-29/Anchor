--!strict
-- Palka di bawah garis air (GameShared/ShipHolds). Permukaan laut menembus lambung dan tidak bisa dilubangi, jadi:
--   * kepala pemain turun lewat tangga -> kameranya beralih halus ke dalam (ShipsConfig.LowerDeckCamera); laut di sekitar
--     tidak digambar selama kamera di dalam;
--   * makin dalam turunnya, layar makin gelap & warnanya makin redup (ShipsConfig.LowerDeckMood);
--   * lentera dek bawah (PointLight ber-Tag "HoldLamp") memakai terang & kelip ShipsConfig.LowerDeckLamp;
--   * dilihat dari dek -> Part Glass "HoldGlass" di mulut tangga: laut yang tembus pandang tidak digambar di belakangnya. Laut
--     lepas solid, jadi selama mulut tangga terlihat ombak sekitar dibuat nyaris solid (OceanRenderer.setBehindGlass).

local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local OceanRenderer = require(ReplicatedStorage.Shared.Ocean.OceanRenderer)
local ShipHolds = require(ReplicatedStorage.GameShared.ShipHolds)
local JumpSteady = require(ReplicatedStorage.Shared.Utils.JumpSteady)
local LocalCharacter = require(script.Parent.Parent.LocalCharacter)

local Mood = Config.Ships.LowerDeckMood
local Lamp = Config.Ships.LowerDeckLamp
local View = Config.Ships.LowerDeckCamera
local LAMP_TAG = "HoldLamp"
local GLASS_NAME = "HoldGlass" -- anak langsung Model kapal, menandai letak & ukuran mulut tangga
local FLIP_X = Vector3.new(-1, 1, 1)
local HATCH_MARGIN = 0.25 -- sudut mulut tangga sejauh ini di luar layar masih dihitung terlihat (fraksi layar)
local WALL_GAP = 0.6 -- jarak kamera dari dinding palka (studs)
local LIFT_RETURN = 10 -- kecepatan titik pandang menyusul tinggi kepala sesudah mendarat
local DECK_ABOVE = 1.4 -- tebal geladak + celah di atas langit-langit; kamera yang melewatinya sudah dianggap di dalam (studs)
local HATCH_ABOVE = 3 -- kepala setinggi ini di atas langit-langit = sedang di mulut tangga; berdiri di dek lebih tinggi (studs)
local WEIGHT_LAG = 0.15 -- saat naik, bobot kamera palka paling banyak tertinggal sebesar ini dari kedalaman kepala
local SETTLED = 0.3 -- selisih jarak kamera yang dianggap sudah sampai (studs)

local weight = 0 -- 0 = kamera bawaan, 1 = kamera palka; naik menurut kedalaman kepala di tangga
local reach = 0 -- jarak kamera ke kepala yang sedang dipakai (studs)
local settled = false -- sudah selesai masuk: dinding memotong kamera dengan cepat lagi
local moodLevel = 0
local steady = JumpSteady.new()
local groundY = 0 -- tinggi kepala (terhadap palka) saat terakhir berpijak
local lift = 0 -- sejauh ini titik pandang ditahan di bawah kepala yang sedang melompat (studs)
local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Include
rayParams.RespectCanCollide = true

local mood: ColorCorrectionEffect? = nil
local daylight = {
	Ambient = Lighting.Ambient,
	OutdoorAmbient = Lighting.OutdoorAmbient,
	EnvironmentDiffuseScale = Lighting.EnvironmentDiffuseScale,
}
local lamps: { [PointLight]: number } = {} -- benih kelip, supaya tiap lentera berkelip sendiri

local HoldController = {}

-- level 0 = siang, 1 = remang penuh. Cahaya langit ikut dipadamkan, kalau tidak lentera tenggelam di ruangan yang terang merata.
local function applyMood(level: number)
	if level == moodLevel then
		return
	end
	moodLevel = level
	local effect = mood
	if not effect then
		effect = Instance.new("ColorCorrectionEffect")
		effect.Name = "LowerDeckMood"
		effect.Parent = Lighting
		mood = effect
	end
	effect.Brightness = Mood.Brightness * level
	effect.Contrast = Mood.Contrast * level
	effect.Saturation = Mood.Saturation * level
	effect.TintColor = Color3.new(1, 1, 1):Lerp(Mood.Tint, level)
	Lighting.Ambient = daylight.Ambient:Lerp(Mood.Ambient, level)
	Lighting.OutdoorAmbient = daylight.OutdoorAmbient:Lerp(Mood.Ambient, level)
	Lighting.EnvironmentDiffuseScale = daylight.EnvironmentDiffuseScale * (1 - level)
end

-- Mendekati `goal` secara halus, lalu berhenti tepat di sana.
local function approach(value: number, goal: number, speed: number, dt: number): number
	local result = math.lerp(goal, value, math.exp(-speed * dt))
	return if math.abs(result - goal) < 0.002 then goal else result
end

local function addLamp(instance: Instance)
	if instance:IsA("PointLight") then
		instance.Brightness = Lamp.Brightness
		instance.Range = Lamp.Range
		instance.Color = Lamp.Color
		lamps[instance] = math.random() * 100
	end
end

-- Nyala api bergoyang halus; hanya dihitung selama pemain / kamera di dalam palka.
local function flicker(hold: BasePart)
	local now = os.clock() * Lamp.Flicker.Speed
	for lamp, seed in lamps do
		if lamp:IsDescendantOf(hold.Parent :: Instance) then
			lamp.Brightness = Lamp.Brightness * (1 + Lamp.Flicker.Amount * 2 * math.noise(now, seed))
		end
	end
end

-- Seberapa jauh kepala sudah meninggalkan mulut tangga (0..1): ke bawah langit-langit, atau ke samping di dalam ruangan.
local function depthInside(hold: BasePart, focus: Vector3): number
	local depth = 1 -- kapal besar punya dua tangga: yang dihitung mulut tangga terdekat
	for _, glass in (hold.Parent :: Instance):GetChildren() do
		if glass.Name == GLASS_NAME and glass:IsA("BasePart") then
			local offset = glass.CFrame:PointToObjectSpace(focus)
			local aside = math.max(math.abs(offset.X) - glass.Size.X / 2, math.abs(offset.Z) - glass.Size.Z / 2, 0)
			depth = math.min(depth, math.clamp(math.max(-offset.Y / View.BlendDepth, aside / View.BlendAside), 0, 1))
		end
	end
	return depth * depth * (3 - 2 * depth)
end

-- Kamera beralih dari letak bawaannya ke bawah langit-langit (bukan ditarik lurus ke kepala), lalu dipotong di depan
-- tangga & dinding. Jaraknya selalu meluncur, supaya tidak pernah melompat saat geladak mulai menghalangi.
local function blendView(hold: BasePart, head: Vector3, camera: Camera, dt: number)
	local native = camera.CFrame.Position - head
	-- Langit-langitnya rendah: titik pandang tidak ikut naik saat melompat, supaya kamera tidak mengangguk.
	local headY = hold.CFrame:PointToObjectSpace(head).Y
	if JumpSteady.jumping() then
		lift = math.max(headY - groundY, 0)
	else
		lift *= math.exp(-LIFT_RETURN * dt)
		groundY = headY - lift
	end
	local held = hold.CFrame.UpVector * lift * weight
	local focus = head - held
	local offset = native:Lerp(ShipHolds.clamp(hold, camera.CFrame.Position - held, WALL_GAP) - focus, weight)
	local distance = offset.Magnitude
	if native.Magnitude < WALL_GAP or distance < 0.1 then
		reach = native.Magnitude -- sudut pandang orang pertama
		return
	end
	rayParams.FilterDescendantsInstances = { hold.Parent :: Instance }
	local hit = Workspace:Raycast(focus, offset, rayParams)
	local free = -steady:filter(-reach, -(if hit then math.max(hit.Distance - WALL_GAP, 0) else distance), dt)
	if weight < 1 then
		settled = false
	elseif math.abs(reach - free) < SETTLED then
		settled = true
	end
	if free > reach then
		reach = approach(reach, free, View.ReturnSpeed, dt)
	else
		reach = approach(reach, free, if settled then View.WallSpeed else View.EnterSpeed, dt)
	end
	if reach <= WALL_GAP then
		return
	end
	-- Arah pandang hanya dikoreksi sebesar pergeseran kamera, jadi di bobot 0 sama persis dengan kamera bawaan.
	local position = focus + offset.Unit * reach
	local look = CFrame.fromRotationBetweenVectors(native.Unit, offset.Unit) * camera.CFrame.LookVector
	camera.CFrame = CFrame.lookAt(position, position + look)
end

-- Ada mulut tangga di layar, dilihat dari atas, cukup dekat untuk terlihat isinya.
local function hatchInView(camera: Camera): boolean
	for _, hold in CollectionService:GetTagged(ShipHolds.Tag) do
		for _, glass in (hold.Parent :: Instance):GetChildren() do
			if glass.Name == GLASS_NAME and glass:IsA("BasePart") then
				local eye = glass.CFrame:PointToObjectSpace(camera.CFrame.Position)
				if eye.Y > 0 and eye.Magnitude < View.HatchDistance then
					local half = glass.Size / 2
					for _, corner in { Vector3.zero, half, -half, half * FLIP_X, half * -FLIP_X } do
						local point, visible = camera:WorldToViewportPoint(glass.CFrame * corner)
						local size = camera.ViewportSize
						local margin = size * HATCH_MARGIN
						if
							visible
							or point.Z > 0
								and point.X > -margin.X
								and point.X < size.X + margin.X
								and point.Y > -margin.Y
								and point.Y < size.Y + margin.Y
						then
							return true
						end
					end
				end
			end
		end
	end
	return false
end

local lastHold: BasePart? = nil
local native: CFrame? = nil -- letak kamera bawaan sebelum dikoreksi di frame terakhir
local corrected: CFrame? = nil

-- Kamera bawaan membaca arah pandang dari CFrame frame sebelumnya. Tanpa dikembalikan dulu, koreksi palka menumpuk dan
-- tundukan kamera pemain berubah sendiri.
local function restoreNative()
	local camera = Workspace.CurrentCamera
	if camera and native and camera.CFrame == corrected and camera.CameraType == Enum.CameraType.Custom then
		camera.CFrame = native
	end
	native, corrected = nil, nil
end

local function step(dt: number)
	local camera = Workspace.CurrentCamera
	if not camera then
		return
	end
	local focus = camera.Focus.Position
	local hold: BasePart? = nil
	if LocalCharacter.alive() then
		hold = ShipHolds.at(focus) or ShipHolds.at(focus - Vector3.yAxis * HATCH_ABOVE)
	end
	local depth = if hold then depthInside(hold, focus) else 0
	weight = math.min(approach(weight, depth, View.BlendSpeed, dt), depth + WEIGHT_LAG)

	-- Palka terakhir tetap dipakai sampai kameranya selesai kembali ke letak bawaan di atas dek.
	local active = hold or lastHold
	local before = camera.CFrame
	local distance = (before.Position - focus).Magnitude
	if active and active.Parent and camera.CameraType == Enum.CameraType.Custom then
		if hold or weight > 0 then
			blendView(active, focus, camera, dt)
		else
			reach = if distance > reach then approach(reach, distance, View.ReturnSpeed, dt) else distance
			if distance - reach > 0.05 then
				camera.CFrame = camera.CFrame.Rotation + (focus + (camera.CFrame.Position - focus).Unit * reach)
			else
				active = nil
			end
		end
		lastHold = active
		native, corrected = before, camera.CFrame
	else
		lastHold, weight, settled = nil, 0, false
		reach = distance
	end

	-- Selama beralih, kamera di dalam tebal geladak juga dihitung di dalam; kalau tidak, laut berkedip sesaat.
	local position = camera.CFrame.Position
	local inside = ShipHolds.at(position)
	if not inside and lastHold then
		inside = ShipHolds.at(position - lastHold.CFrame.UpVector * DECK_ABOVE)
	end
	OceanRenderer.setHidden(inside ~= nil)
	OceanRenderer.setBehindGlass(hatchInView(camera))
	applyMood(approach(moodLevel, weight, Mood.FadeSpeed, dt))
	if hold or inside then
		flicker((hold or inside) :: BasePart)
	end
end

function HoldController:Start()
	CollectionService:GetInstanceAddedSignal(LAMP_TAG):Connect(addLamp)
	CollectionService:GetInstanceRemovedSignal(LAMP_TAG):Connect(function(instance)
		lamps[instance :: PointLight] = nil
	end)
	for _, instance in CollectionService:GetTagged(LAMP_TAG) do
		addLamp(instance)
	end
	RunService:BindToRenderStep("ShipHoldRestore", Enum.RenderPriority.Camera.Value - 1, restoreNative)
	-- Sesudah semua pengubah kamera lain (AimLock, FogCamera, CameraKick, Fov).
	RunService:BindToRenderStep("ShipHold", Enum.RenderPriority.Camera.Value + 6, step)
end

return HoldController
