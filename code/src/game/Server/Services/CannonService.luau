--!strict
-- CannonService (server): meriam kapal sesi & meriam Fortress (model: World/CannonFactory), klaim kursi, validasi
-- tembakan & zona timing bar.
-- Kontrak objek (dilas ke PrimaryPart Model induknya: Hull kapal atau alas di Fortress):
--   Model "Cannon" (Tag "ShipCannon"; Attribute Index, UserId = pemakai/0, ReadyAt = time() server siap tembak,
--     MaxRange, CannonId = id meriam kapal pemain untuk VFX)
--     Part "Base" (PrimaryPart, + ProximityPrompt "CannonPrompt"), Part "Barrel" > Attachment "Muzzle",
--     Seat "CannonSeat" (tak terlihat, di belakang laras).
-- Attribute tambahan: FreeAmmo = true (peluru gratis, meriam rebutan quest), Disabled = true (macet: tidak bisa dipakai).
-- Klien meminta lewat CombatActionService: FireCannon { Target, At }, LeaveCannon.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Ballistics = require(ReplicatedStorage.GameShared.Ballistics)
local CannonAim = require(ReplicatedStorage.GameShared.CannonAim)
local CannonTiming = require(ReplicatedStorage.GameShared.CannonTiming)
local NoCooldown = require(ReplicatedStorage.GameShared.NoCooldown)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local Interaction = require(script.Parent.Parent.Interaction)
local CannonFactory = require(script.Parent.Parent.World.CannonFactory)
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

export type Stats = { Damage: number, LandDamage: number, Reload: number, Range: number }
export type InstallOptions = { FreeAmmo: boolean? }

local SHIP_STATS: Stats = {
	Damage = CannonConfig.Damage,
	LandDamage = CannonConfig.LandDamage,
	Reload = CannonConfig.ReloadTime,
	Range = CannonConfig.MaxRange,
}

local seatOfPlayer: { [Player]: Seat } = {}
local statsOf: { [Instance]: Stats } = {}

local function statsFor(cannon: Model): Stats
	return statsOf[cannon] or SHIP_STATS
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

local function hasFreeAmmo(cannon: Model): boolean
	return cannon:GetAttribute("FreeAmmo") == true
end

local function isDisabled(cannon: Model): boolean
	return cannon:GetAttribute("Disabled") == true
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
		SeatExit.eject(seat)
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
	prompt.Enabled = occupant == nil and not isDisabled(cannon)
end

local function buildCannon(
	model: Model,
	hull: BasePart,
	cannonId: string,
	index: number,
	relative: CFrame,
	freeAmmo: boolean?
): Model
	local cannon = CannonFactory.build(cannonId)
	cannon.Name = "Cannon"
	cannon:SetAttribute("Index", index)
	cannon:SetAttribute("UserId", 0)
	cannon:SetAttribute("ReadyAt", time())
	cannon:SetAttribute("MaxRange", SHIP_STATS.Range)
	cannon:SetAttribute("FreeAmmo", freeAmmo)
	local pivot = cannon:GetPivot() -- dicatat dulu: ikut berubah begitu Base dipindah
	for _, part in cannon:GetDescendants() do
		if part:IsA("BasePart") then
			part.Anchored = false
			part.CanTouch = false
			part.Massless = true
			attach(hull, part, relative * pivot:ToObjectSpace(part.CFrame))
		end
	end
	local base = cannon.PrimaryPart :: BasePart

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

	local prompt = Prompts.create(base, {
		Name = "CannonPrompt",
		ActionText = "Use Cannon",
		ObjectText = "Cannon",
		MaxActivationDistance = CannonConfig.ActivationDistance,
	})

	prompt.Triggered:Connect(function(player)
		local _, humanoid = CharacterCheck.aliveRoot(player)
		if
			not humanoid
			or seat.Occupant
			or isDisabled(cannon)
			or seatOfPlayer[player]
			or player:GetAttribute("Carrying") ~= nil
			or not Interaction.canUse(player, base.Position, CannonConfig.ActivationDistance)
		then
			return
		end
		if not hasFreeAmmo(cannon) and InventoryService:GetSpendable(player, AMMO) < CannonConfig.AmmoPerShot then
			Net.event("GameNotify"):FireClient(player, { Type = "CannonDenied", Error = "NoCannonball" })
			return
		end
		seat:Sit(humanoid)
	end)
	seat:GetPropertyChangedSignal("Occupant"):Connect(function()
		onOccupantChanged(cannon, seat, prompt)
	end)

	CollectionService:AddTag(cannon, TAG)
	cannon.Parent = model
	return cannon
end

local function buildAll()
	local model, hull = ShipService:WaitForShip()
	local stats = ShipService:GetStats()
	local cannonId = ShipService:GetCannonId()
	for index, relative in stats.Cannons do
		local cannon = buildCannon(model, hull, cannonId, index, relative)
		cannon:SetAttribute("CannonId", cannonId)
	end
end

local function vacateAll(ship: Model): { Model }
	local cannons: { Model } = {}
	for _, cannon in CollectionService:GetTagged(TAG) do
		if cannon:IsA("Model") and cannon:IsDescendantOf(ship) then
			CannonService:Vacate(cannon)
			table.insert(cannons, cannon)
		end
	end
	return cannons
end

function CannonService:Start()
	task.spawn(buildAll)
	ShipService.Replaced:Connect(function(old: Model)
		vacateAll(old)
		buildAll()
	end)
	ShipService.PartsChanged:Connect(function()
		local ship = ShipService:GetSessionShip()
		if ship then
			for _, cannon in vacateAll(ship) do
				cannon:Destroy()
			end
			buildAll()
		end
	end)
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

-- Lepaskan peluru dan mulai isi ulang. `shooter` nil = kru AI.
local function launch(cannon: Model, origin: Vector3, aimed: Vector3, multiplier: number, shooter: Player?)
	local stats = statsFor(cannon)
	local reload = if shooter then NoCooldown.seconds(shooter, stats.Reload) else stats.Reload
	cannon:SetAttribute("ReadyAt", time() + reload)
	local cannonId = cannon:GetAttribute("CannonId")
	CannonballService:Fire({
		Origin = origin,
		Velocity = Ballistics.solve(origin, aimed),
		Damage = stats.Damage * multiplier,
		LandDamage = stats.LandDamage * multiplier,
		Team = "Crew",
		Shooter = shooter,
		ByCrewAi = shooter == nil,
		CannonId = if type(cannonId) == "string" then cannonId else nil,
	})
end

-- request = { Target: Vector3, At: number }.
function CannonService:Fire(player: Player, request: { Target: Vector3, At: number }): (boolean, string?)
	local seat, cannon, hull = seatInfo(player)
	if not seat or not cannon or not hull or isDisabled(cannon) then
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
	if not hasFreeAmmo(cannon) and not InventoryService:Remove(player, AMMO, CannonConfig.AmmoPerShot) then
		return false, "NoCannonball"
	end

	local origin = muzzle.WorldPosition
	local forward = (cannon.PrimaryPart :: BasePart).CFrame.LookVector
	local aimed = CannonAim.clamp(origin, forward, request.Target, statsFor(cannon).Range)
	local zone, multiplier = CannonTiming.evaluate(CannonTiming.position(at - readyAt))
	if zone == "Miss" then
		-- Digeser ke samping (bukan maju/mundur) supaya tulisan "Missed!" tidak berakhir dengan kena.
		local scatter = CannonConfig.MissScatter
		local side = Vector3.new(aimed.Z - origin.Z, 0, origin.X - aimed.X).Unit
		local distance = scatter.Min + math.random() * (scatter.Max - scatter.Min)
		aimed += side * distance * (if math.random() < 0.5 then -1 else 1)
	end

	launch(cannon, origin, aimed, multiplier, player)
	return true, nil
end

-- ===== Untuk Fortress (FortBuildService) =====

-- Pasang meriam di `model` (PrimaryPart = alas yang di-anchor), menghadap -Z alas itu.
function CannonService:Install(model: Model, relative: CFrame, stats: Stats, options: InstallOptions?): Model
	local base = model.PrimaryPart :: BasePart
	local freeAmmo = if options then options.FreeAmmo else nil
	local cannon = buildCannon(model, base, ShipService:GetStats().CannonId, 1, relative, freeAmmo)
	cannon.Destroying:Once(function()
		statsOf[cannon] = nil
	end)
	CannonService:SetStats(cannon, stats)
	return cannon
end

function CannonService:SetStats(cannon: Model, stats: Stats)
	statsOf[cannon] = stats
	cannon:SetAttribute("MaxRange", stats.Range)
end

-- Turunkan pemakainya. Panggil sebelum menghapus meriam.
function CannonService:Vacate(cannon: Model)
	for player, seat in seatOfPlayer do
		if seat.Parent == cannon then
			CannonService:Leave(player)
			seatOfPlayer[player] = nil
			setJump(player, true)
		end
	end
end

-- Macet / pulih. Yang macet menurunkan pemakainya dan tombolnya hilang.
function CannonService:SetDisabled(cannon: Model, disabled: boolean)
	cannon:SetAttribute("Disabled", if disabled then true else nil)
	if disabled then
		CannonService:Vacate(cannon)
	end
	local prompt = cannon:FindFirstChild("CannonPrompt", true)
	if prompt and prompt:IsA("ProximityPrompt") then
		prompt.Enabled = not disabled and CannonService:IsVacant(cannon)
	end
end

-- ===== Untuk kru AI (CrewAi/Actions/Gunnery) =====

local function partsOf(cannon: Model): (Attachment?, BasePart?)
	local barrel = cannon:FindFirstChild("Barrel")
	local muzzle = barrel and barrel:FindFirstChild("Muzzle")
	return if muzzle and muzzle:IsA("Attachment") then muzzle else nil, cannon.PrimaryPart
end

-- Semua meriam kapal sesi.
function CannonService:GetCannons(): { Model }
	local ship = ShipService:GetSessionShip()
	local list: { Model } = {}
	for _, cannon in CollectionService:GetTagged(TAG) do
		if ship and cannon:IsA("Model") and cannon:IsDescendantOf(ship) then
			table.insert(list, cannon)
		end
	end
	return list
end

-- Tidak diduduki pemain. Kru AI tidak menduduki kursinya, jadi pemain selalu bisa mengambil alih.
function CannonService:IsVacant(cannon: Model): boolean
	return cannon:GetAttribute("UserId") == 0
end

function CannonService:IsReady(cannon: Model): boolean
	return time() >= (cannon:GetAttribute("ReadyAt") or 0) :: number
end

-- Tempat berdiri penembak (dunia).
function CannonService:GetStand(cannon: Model): Vector3
	local seat = cannon:FindFirstChild("CannonSeat")
	return if seat and seat:IsA("BasePart") then seat.Position else cannon:GetPivot().Position
end

-- `position` berada di jarak dan sudut tembak meriam ini.
function CannonService:CanReach(cannon: Model, position: Vector3): boolean
	local muzzle, base = partsOf(cannon)
	if not muzzle or not base then
		return false
	end
	local aimed = CannonAim.clamp(muzzle.WorldPosition, base.CFrame.LookVector, position, statsFor(cannon).Range)
	return ((aimed - position) * Vector3.new(1, 0, 1)).Magnitude <= CannonConfig.ReachTolerance
end

-- Tembakan kru AI tanpa timing bar; `damageRatio` menggantikan pengali zonanya. Amunisi diurus pemanggil.
function CannonService:FireFor(cannon: Model, target: Vector3, damageRatio: number): boolean
	local muzzle, base = partsOf(cannon)
	if not muzzle or not base or not CannonService:IsVacant(cannon) or not CannonService:IsReady(cannon) then
		return false
	end
	local origin = muzzle.WorldPosition
	local aimed = CannonAim.clamp(origin, base.CFrame.LookVector, target, statsFor(cannon).Range)
	launch(cannon, origin, aimed, damageRatio, nil)
	return true
end

return CannonService
