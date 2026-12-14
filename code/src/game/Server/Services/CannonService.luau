--!strict
-- CannonService (server): meriam greybox di kapal sesi, klaim kursi, validasi tembakan & zona timing bar.
-- Kontrak objek (di dalam Model kapal, dilas ke Hull):
--   Model "Cannon" (Tag "ShipCannon"; Attribute Index, UserId = pemakai/0, ReadyAt = time() server siap tembak)
--     Part "Base" (PrimaryPart, + ProximityPrompt "CannonPrompt"), Part "Barrel" > Attachment "Muzzle",
--     Seat "CannonSeat" (tak terlihat, di belakang laras).
-- Klien meminta lewat CombatActionService: FireCannon { Target, At }, LeaveCannon.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Ballistics = require(ReplicatedStorage.GameShared.Ballistics)
local CannonAim = require(ReplicatedStorage.GameShared.CannonAim)
local CannonTiming = require(ReplicatedStorage.GameShared.CannonTiming)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local SeatExit = require(script.Parent.Parent.World.SeatExit)
local CannonballService = require(script.Parent.CannonballService)
local GameSessionService = require(script.Parent.GameSessionService)
local InventoryService = require(script.Parent.InventoryService)
local ShipService = require(script.Parent.ShipService)

local CannonConfig = Config.Combat.Cannon
local Build = CannonConfig.Build
local TAG = "ShipCannon"
local AMMO = "Cannonball"

local CannonService = {}

local seatOfPlayer: { [Player]: Seat } = {}

local function addPart(parent: Instance, name: string, size: Vector3, color: Color3): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.Color = color
	part.Material = Enum.Material.SmoothPlastic
	part.CanCollide = false
	part.CanTouch = false
	part.Massless = true
	part.Parent = parent
	return part
end

-- Menempel `part` ke Hull pada posisi relatif `relative` (Weld + C0, bukan WeldConstraint).
local function attach(hull: BasePart, part: BasePart, relative: CFrame)
	part.CFrame = hull.CFrame * relative
	local weld = Instance.new("Weld")
	weld.Part0 = hull
	weld.Part1 = part
	weld.C0 = relative
	weld.Parent = part
end

local function setJump(player: Player, enabled: boolean)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid:SetStateEnabled(Enum.HumanoidStateType.Jumping, enabled)
	end
end

local function onOccupantChanged(cannon: Model, seat: Seat, prompt: ProximityPrompt)
	local occupant = seat.Occupant
	local player = occupant and Players:GetPlayerFromCharacter(occupant.Parent)
	if occupant and (not player or not GameSessionService:IsMember(player)) then
		local weld = seat:FindFirstChild("SeatWeld")
		if weld then
			weld:Destroy()
		end
		return
	end
	local previous = (cannon:GetAttribute("UserId") or 0) :: number
	local userId = if player then player.UserId else 0
	if userId == previous then
		return
	end
	local previousPlayer = if previous ~= 0 then Players:GetPlayerByUserId(previous) else nil
	if previousPlayer then
		seatOfPlayer[previousPlayer] = nil
		-- Jeda sebelum Jump aktif lagi agar Space yang baru dilepas tidak memicu lompatan.
		task.delay(Build.JumpRestoreDelay, function()
			if previousPlayer.Parent and not seatOfPlayer[previousPlayer] then
				setJump(previousPlayer, true)
			end
		end)
	end
	cannon:SetAttribute("UserId", userId)
	if player then
		seatOfPlayer[player] = seat
		setJump(player, false)
	end
	prompt.Enabled = occupant == nil
end

local function buildCannon(model: Model, hull: BasePart, index: number, relative: CFrame)
	local cannon = Instance.new("Model")
	cannon.Name = "Cannon"
	cannon:SetAttribute("Index", index)
	cannon:SetAttribute("UserId", 0)
	cannon:SetAttribute("ReadyAt", time())

	local baseSize = Build.BaseSize
	local base = addPart(cannon, "Base", baseSize, Color3.fromRGB(95, 70, 45))
	attach(hull, base, relative * CFrame.new(0, baseSize.Y / 2, 0))

	-- Silinder berporos X: diputar 90 derajat agar poros menjadi arah laras (-Z lokal).
	local barrel = addPart(
		cannon,
		"Barrel",
		Vector3.new(Build.BarrelLength, Build.BarrelDiameter, Build.BarrelDiameter),
		Color3.fromRGB(40, 40, 44)
	)
	barrel.Shape = Enum.PartType.Cylinder
	attach(
		hull,
		barrel,
		relative
			* CFrame.new(0, Build.BarrelHeight, -Build.BarrelLength / 2 + baseSize.Z / 2)
			* CFrame.Angles(0, math.rad(90), 0)
	)
	local muzzle = Instance.new("Attachment")
	muzzle.Name = "Muzzle"
	muzzle.Position = Vector3.new(Build.BarrelLength / 2, 0, 0)
	muzzle.Parent = barrel

	local seat = Instance.new("Seat")
	seat.Name = "CannonSeat"
	seat.Size = Build.SeatSize
	seat.Transparency = 1
	seat.CanCollide = false
	seat.CanTouch = false
	seat.CanQuery = false
	seat.Massless = true
	seat.Parent = cannon
	attach(hull, seat, relative * CFrame.new(0, Build.SeatSize.Y / 2, Build.SeatBack))

	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "CannonPrompt"
	prompt.ActionText = "Use Cannon"
	prompt.ObjectText = "Cannon"
	prompt.HoldDuration = 0
	prompt.MaxActivationDistance = CannonConfig.ActivationDistance
	prompt.RequiresLineOfSight = false
	prompt.Parent = base

	prompt.Triggered:Connect(function(player)
		local _, humanoid = CharacterCheck.aliveRoot(player)
		if
			not humanoid
			or seat.Occupant
			or humanoid.SeatPart
			or seatOfPlayer[player]
			or player:GetAttribute("CarryingTreasure") ~= nil
			or not GameSessionService:IsMember(player)
		then
			return
		end
		if InventoryService:GetAmount(player, AMMO) < CannonConfig.AmmoPerShot then
			Net.event("GameNotify"):FireClient(player, { Type = "CannonDenied", Error = "NoCannonball" })
			return
		end
		seat:Sit(humanoid)
	end)
	seat:GetPropertyChangedSignal("Occupant"):Connect(function()
		onOccupantChanged(cannon, seat, prompt)
	end)

	cannon.PrimaryPart = base
	CollectionService:AddTag(cannon, TAG)
	cannon.Parent = model
end

local function buildAll()
	local model: Model? = ShipService:GetSessionShip()
	while not model or not model.PrimaryPart do
		task.wait(0.5)
		model = ShipService:GetSessionShip()
	end
	local hull = model.PrimaryPart :: BasePart
	for index, relative in ShipService:GetStats().Cannons do
		buildCannon(model, hull, index, relative)
	end
end

function CannonService:Start()
	task.spawn(buildAll)
	Players.PlayerRemoving:Connect(function(player)
		seatOfPlayer[player] = nil
	end)
end

local function seatInfo(player: Player): (Seat?, Model?, BasePart?)
	local seat = seatOfPlayer[player]
	local cannon = seat and seat.Parent
	local ship = cannon and cannon.Parent
	if not seat or not cannon or not cannon:IsA("Model") or not ship or not ship:IsA("Model") then
		return nil, nil, nil
	end
	local hull = ship.PrimaryPart
	local occupant = seat.Occupant
	if not hull or not occupant or Players:GetPlayerFromCharacter(occupant.Parent) ~= player then
		return nil, nil, nil
	end
	return seat, cannon, hull
end

function CannonService:Leave(player: Player): (boolean, string?)
	local seat, _, hull = seatInfo(player)
	if not seat or not hull then
		return false, "Invalid"
	end
	SeatExit.leave(seat, hull)
	return true, nil
end

-- request = { Target: Vector3, At: number }.
function CannonService:Fire(player: Player, request: { Target: Vector3, At: number }): (boolean, string?)
	local seat, cannon, hull = seatInfo(player)
	if not seat or not cannon or not hull then
		return false, "Invalid"
	end
	local barrel = cannon:FindFirstChild("Barrel")
	local muzzle = barrel and barrel:FindFirstChild("Muzzle")
	if not muzzle or not muzzle:IsA("Attachment") then
		return false, "Invalid"
	end

	local now = time()
	local readyAt = (cannon:GetAttribute("ReadyAt") or 0) :: number
	local at = request.At
	if now < readyAt or at < readyAt then
		return false, "Cooldown"
	end
	if math.abs(at - now) > CannonConfig.Timing.LatencyTolerance then
		return false, "Invalid"
	end
	if not InventoryService:Remove(player, AMMO, CannonConfig.AmmoPerShot) then
		return false, "NoCannonball"
	end

	local origin = muzzle.WorldPosition
	local forward = (cannon.PrimaryPart :: BasePart).CFrame.LookVector
	local aimed = CannonAim.clamp(origin, forward, request.Target)
	local zone, multiplier = CannonTiming.evaluate(CannonTiming.position(at - readyAt))
	if zone == "Miss" then
		-- Digeser ke samping (bukan maju/mundur) supaya tulisan "Missed!" tidak berakhir dengan kena.
		local scatter = CannonConfig.MissScatter
		local side = Vector3.new(aimed.Z - origin.Z, 0, origin.X - aimed.X).Unit
		local distance = scatter.Min + math.random() * (scatter.Max - scatter.Min)
		aimed += side * distance * (if math.random() < 0.5 then -1 else 1)
	end

	cannon:SetAttribute("ReadyAt", now + CannonConfig.ReloadTime)
	CannonballService:Fire({
		Origin = origin,
		Velocity = Ballistics.solve(origin, aimed),
		Damage = CannonConfig.Damage * multiplier,
		LandDamage = CannonConfig.LandDamage * multiplier,
		Team = "Crew",
		Shooter = player,
	})
	return true, nil
end

return CannonService
