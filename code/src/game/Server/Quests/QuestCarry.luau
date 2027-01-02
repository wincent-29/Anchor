--!strict
-- Barang misi yang dibawa dua tangan (Beacon Gem, lentera) di atas CarryService. Tidak bisa hilang & tidak bisa dibawa pergi:
-- hanya bisa ditaruh di daratan pulau itu, dan kembali ke tempat asalnya bila tercebur, dibawa terlalu jauh, atau ditinggal.
--   local carry = QuestCarry.new(ctx, { Model, Home, Key, Label, Prompt = { Action, Object, Hold }, Settings })
--     Settings = { Speed, HoldOffset, Distance, LeashDistance, IdleSeconds, IdleDistance }
--     CanRest(position)? = syarat tambahan tempat meletakkan (mis. bukan dasar danau)
--   carry:State() -> "Home" | "Carried" | "Dropped" ; carry:Holder() ; carry:Position()
--   carry:OnChanged(fungsi) ; carry:ReturnHome() ; carry:Consume() (barangnya terpakai)

local CarryService = require(script.Parent.Parent.Services.CarryService)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local PropFactory = require(script.Parent.Parent.World.PropFactory)
local WorldLabel = require(script.Parent.Parent.World.WorldLabel)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local QuestContext = require(script.Parent.QuestContext)

local CHECK_INTERVAL = 0.5
local LOWEST = -3 -- pijakan lebih rendah dari ini terhadap permukaan tanah = di dalam air (studs)
local LABEL = { Height = 2.6, MaxDistance = 90 }

export type Settings = {
	Speed: number,
	HoldOffset: CFrame,
	Distance: number,
	LeashDistance: number,
	IdleSeconds: number,
	IdleDistance: number,
}
export type Options = {
	Model: Model,
	Home: CFrame,
	Key: string,
	Label: string,
	Prompt: { Action: string, Object: string, Hold: number },
	Settings: Settings,
	CanRest: ((position: Vector3) -> boolean)?,
}
export type State = "Home" | "Carried" | "Dropped"

local QuestCarry = {}
QuestCarry.__index = QuestCarry

function QuestCarry.new(ctx: QuestContext.Context, options: Options)
	local settings = options.Settings
	local model = options.Model
	PropFactory.makeCarriable(model)
	model:PivotTo(options.Home);
	(model.PrimaryPart :: BasePart).Anchored = true
	local label = WorldLabel.create(model.PrimaryPart :: BasePart, options.Label, LABEL)
	model.Parent = ctx:Folder()
	local prompt = Prompts.create(model.PrimaryPart :: BasePart, {
		Name = "QuestCarryPrompt",
		ActionText = options.Prompt.Action,
		ObjectText = options.Prompt.Object,
		HoldDuration = options.Prompt.Hold,
		MaxActivationDistance = settings.Distance,
	})

	local self = setmetatable({
		_ctx = ctx,
		_state = "Home" :: State,
		_watchers = {} :: { () -> () },
		_home = options.Home,
		_idle = 0,
		_gone = false,
		_item = nil :: any,
	}, QuestCarry)

	local function set(state: State)
		self._state = state
		label.Visible = state ~= "Carried" -- jangan menutupi kepala pembawanya
		self._idle = 0
		for _, watcher in self._watchers do
			watcher()
		end
	end
	self._item = CarryService:Add({
		Model = model,
		Prompt = prompt,
		Key = options.Key,
		Speed = settings.Speed,
		HoldOffset = settings.HoldOffset,
		Distance = settings.Distance,
		Home = options.Home,
		CanRest = function(hit: RaycastResult): boolean
			return hit.Instance:IsDescendantOf(ctx.Island)
				and ctx.Top:PointToObjectSpace(hit.Position).Y >= LOWEST
				and (not options.CanRest or options.CanRest(hit.Position))
		end,
		Taken = function()
			set("Carried")
		end,
		Rested = function(_, returned)
			set(if returned then "Home" else "Dropped")
		end,
	})
	ctx:Add(function()
		self:Consume()
	end)

	local half = ctx.Ground.Size / 2 + Vector3.one * settings.LeashDistance
	ctx:Every(CHECK_INTERVAL, function(dt)
		if self._gone then
			return
		end
		local holder = self:Holder()
		if holder then
			local root = CharacterCheck.aliveRoot(holder)
			local offset = if root then ctx.Top:PointToObjectSpace(root.Position) else nil
			if offset and (math.abs(offset.X) > half.X or math.abs(offset.Z) > half.Z) then
				self:ReturnHome()
			end
		elseif self._state == "Dropped" then
			local alone = #ctx:Nearby(self:Position(), settings.IdleDistance) == 0
			self._idle = if alone then self._idle + dt else 0
			if self._idle >= settings.IdleSeconds then
				self:ReturnHome()
			end
		end
	end)
	return self
end

export type Carry = typeof(QuestCarry.new(nil :: any, nil :: any))

function QuestCarry.State(self: Carry): State
	return self._state
end

function QuestCarry.Holder(self: Carry): Player?
	return self._item.Holder or self._item.OwnerPlayer
end

function QuestCarry.AddDropoff(self: Carry, point: Vector3, radius: number, deliver: (player: Player) -> boolean)
	CarryService:AddDropoff(self._item, point, radius, deliver)
end

function QuestCarry.Position(self: Carry): Vector3
	return if self._gone then self._home.Position else self._item.Model:GetPivot().Position
end

function QuestCarry.OnChanged(self: Carry, callback: () -> ())
	table.insert(self._watchers, callback)
end

function QuestCarry.ReturnHome(self: Carry)
	if not self._gone and self._state ~= "Home" then
		CarryService:MoveTo(self._item, self._home)
	end
end

function QuestCarry.Consume(self: Carry)
	if not self._gone then
		self._gone = true
		CarryService:Remove(self._item)
	end
end

return QuestCarry
