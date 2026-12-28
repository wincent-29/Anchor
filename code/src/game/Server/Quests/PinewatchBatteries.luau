--!strict
-- Pinewatch Fort: tiga baterai meriam. Penjaganya kalah = meriamnya bisa dipakai kru (peluru gratis). Peluru kapal yang jatuh di
-- dekat meriam membuatnya macet sampai diperbaiki.
-- Meriam yang bisa diduduki tidak terlihat dan ditaruh di luar Landmasses, di belakang mesh meriam besar yang sudah ada.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local CannonService = require(script.Parent.Parent.Services.CannonService)
local LifeService = require(script.Parent.Parent.Services.LifeService)
local QuestContext = require(script.Parent.QuestContext)

local FOLDER = "PinewatchGuns"

type Gun = {
	Position: Vector3, -- tengah alas meriam
	Frame: CFrame, -- alas meriam, -Z = arah laut
	Cannon: Model?,
	Jammed: boolean,
	SafeUntil: number,
}
export type Battery = {
	Info: any, -- satu entri Config.Batteries
	Center: Vector3,
	Captured: boolean,
	Guns: { Gun },
}
export type Batteries = {
	List: { Battery },
	Count: () -> number,
	Aim: (battery: Battery) -> Vector3?,
	Impact: (position: Vector3) -> (),
}

local PinewatchBatteries = {}

local function findGuns(ctx: QuestContext.Context, info: any): { Gun }
	local guns: { Gun } = {}
	for _, entry in info.Guns do
		local block = ctx:BlockNear("Cannon", entry.Block)
		if block then
			local frame = block.CFrame * CFrame.new(0, -block.Size.Y / 2, 0)
			table.insert(guns, {
				Position = frame.Position,
				Frame = frame,
				Cannon = nil,
				Jammed = false,
				SafeUntil = 0,
			})
		end
	end
	return guns
end

-- `onCaptured(battery)` dipanggil sekali tiap baterai.
function PinewatchBatteries.new(ctx: QuestContext.Context, onCaptured: (battery: Battery) -> ()): Batteries
	local config = ctx.Config
	local text = ctx.Text
	local gunConfig, jamConfig = config.Gun, config.Jam
	local list: { Battery } = {}

	local folder = Instance.new("Folder")
	folder.Name = FOLDER
	folder.Parent = Workspace:FindFirstChild("World") or Workspace
	ctx:Add(folder)
	ctx:Add(function() -- dijalankan sebelum foldernya dihapus: pemakainya turun dulu
		for _, battery in list do
			for _, gun in battery.Guns do
				if gun.Cannon then
					CannonService:Vacate(gun.Cannon)
				end
			end
		end
	end)

	local function install(gun: Gun)
		local holder = Instance.new("Model")
		holder.Name = "BatteryGun"
		local plate = Instance.new("Part")
		plate.Name = "Plate"
		plate.Anchored = true
		plate.CanCollide, plate.CanQuery, plate.CanTouch = false, false, false
		plate.Transparency = 1
		plate.Size = gunConfig.PlateSize
		plate.CFrame = gun.Frame * CFrame.new(gunConfig.Mount) * CFrame.new(0, -plate.Size.Y / 2, 0)
		plate.Parent = holder
		holder.PrimaryPart = plate
		holder.Parent = folder
		local cannon =
			CannonService:Install(holder, CFrame.new(0, plate.Size.Y / 2, 0), gunConfig.Stats, { FreeAmmo = true })
		for _, part in cannon:GetDescendants() do
			if part:IsA("BasePart") then
				part.Transparency = 1
				part.CanCollide = false
				part.CanQuery = false
				part.CastShadow = false
			end
		end
		local muzzle = cannon:FindFirstChild("Muzzle", true)
		if muzzle and muzzle:IsA("Attachment") then
			muzzle.WorldPosition = gun.Frame * gunConfig.Muzzle
		end
		gun.Cannon = cannon
	end

	local function jam(gun: Gun)
		local cannon = gun.Cannon
		if not cannon then
			return
		end
		gun.Jammed = true
		for _, player in ctx:Nearby(gun.Position, jamConfig.PromptDistance) do
			ctx:Tell(player, text.GunJammed)
		end
		CannonService:SetDisabled(cannon, true)
		local anchor: BasePart
		local prompt = ctx:Prompt(gun.Frame * CFrame.new(jamConfig.PromptOffset), {
			Action = text.Repair.Action,
			Object = text.Repair.Object,
			Hold = jamConfig.Hold,
			Distance = jamConfig.PromptDistance,
		}, function()
			if gun.Jammed then
				gun.Jammed = false
				gun.SafeUntil = os.clock() + jamConfig.SafeSeconds
				CannonService:SetDisabled(cannon, false)
				anchor:Destroy()
			end
		end)
		anchor = prompt.Parent :: BasePart
		local smoke = Instance.new("ParticleEmitter")
		smoke.Color = ColorSequence.new(jamConfig.SmokeColor)
		smoke.Rate = jamConfig.SmokeRate
		smoke.Lifetime = NumberRange.new(1.2, 2)
		smoke.Speed = NumberRange.new(3, 6)
		smoke.SpreadAngle = Vector2.new(20, 20)
		smoke.Size = NumberSequence.new(1.5, 4.5)
		smoke.Transparency = NumberSequence.new(0.35, 1)
		smoke.Parent = anchor
	end

	for _, info in config.Batteries do
		local battery: Battery = {
			Info = info,
			Center = ctx:Place(info.Place).Position,
			Captured = false,
			Guns = findGuns(ctx, info),
		}
		table.insert(list, battery)
		ctx:OnProgress(info.Group, function(dead, total)
			if dead < total or battery.Captured then
				return
			end
			battery.Captured = true
			for _, gun in battery.Guns do
				install(gun)
			end
			onCaptured(battery)
		end)
		ctx:Release(info.Group)
	end

	local batteries = { List = list }

	function batteries.Count(): number
		local count = 0
		for _, battery in list do
			if battery.Captured then
				count += 1
			end
		end
		return count
	end

	-- Sasaran kapal di baterai ini: meriam acak yang masih jalan, atau meriam mana pun.
	function batteries.Aim(battery: Battery): Vector3?
		local working: { Gun } = {}
		for _, gun in battery.Guns do
			if not gun.Jammed then
				table.insert(working, gun)
			end
		end
		local choices = if #working > 0 then working else battery.Guns
		return if #choices > 0 then choices[ctx.Random:NextInteger(1, #choices)].Position else nil
	end

	-- Peluru kapal jatuh di `position`: melukai ringan pemain dan membuat meriam terdekat macet.
	function batteries.Impact(position: Vector3)
		for _, player in ctx:Nearby(position, config.Fleet.ImpactRadius) do
			LifeService:Damage(player, config.Fleet.ImpactDamage)
		end
		for _, battery in list do
			local jammed = 0
			local hit: Gun?, hitDistance = nil, jamConfig.Radius
			for _, gun in battery.Guns do
				local distance = Flat.distance(gun.Position, position)
				if gun.Jammed then
					jammed += 1
				elseif distance <= hitDistance and os.clock() >= gun.SafeUntil then
					hit, hitDistance = gun, distance
				end
			end
			if battery.Captured and hit and jammed < math.min(jamConfig.MaxPerBattery, #battery.Guns - 1) then
				jam(hit)
			end
		end
	end

	return batteries
end

return PinewatchBatteries
