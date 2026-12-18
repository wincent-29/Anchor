--!strict
-- Data katalog Shop untuk tampilan: daftar item per kategori, baris statistik (dibaca dari Config game, tidak
-- disalin), status milik, dan model preview. Server tetap satu-satunya sumber kepemilikan & pembelian.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Text = require(script.Parent.Text)

local ShopConfig = Config.Shop

export type StatLine = { Label: string, Value: string }

local Catalog = {}

function Catalog.items(category: string): { any }
	local list = {}
	for _, item in ShopConfig.Catalog do
		if item.Category == category then
			table.insert(list, item)
		end
	end
	table.sort(list, function(a, b)
		if a.Tier ~= b.Tier then
			return a.Tier < b.Tier
		end
		return a.Price < b.Price
	end)
	return list
end

function Catalog.byId(id: string): any
	for _, item in ShopConfig.Catalog do
		if item.Id == id then
			return item
		end
	end
	return nil
end

-- Item paket starter dimiliki semua pemain; item lain menunggu data kepemilikan dari server (belum ada).
function Catalog.isOwned(item: any): boolean
	return item.Starter == true
end

-- Komponen starter selalu terpasang di kapal starter.
function Catalog.isEquipped(item: any): boolean
	return item.Starter == true
end

function Catalog.statLines(item: any): { StatLine }
	local ship = (Config.Ships.Stats :: any)[item.Ship]
	local cannon = Config.Combat.Cannon
	local stats, units = Text.Stats, Text.Units
	local lines: { StatLine } = {}
	local function add(label: string, value: string)
		table.insert(lines, { Label = label, Value = value })
	end
	if item.Category == "Hull" and ship then
		add(stats.MaxHealth, tostring(ship.MaxHealth))
		add(stats.Storage, tostring(ship.StorageSlots))
		add(stats.CannonSlots, tostring(#ship.Cannons))
	elseif item.Category == "Helm" and ship then
		add(stats.TurnSpeed, units.DegreesPerSecond:format(math.round(math.deg(ship.TurnSpeed))))
	elseif item.Category == "Sail" and ship then
		add(stats.TopSpeed, units.Speed:format(ship.MaxSpeed))
		add(stats.Acceleration, tostring(ship.Acceleration))
	elseif item.Category == "Cannon" then
		add(stats.Damage, tostring(cannon.Damage))
		add(stats.Reload, units.Seconds:format(tostring(cannon.ReloadTime)))
		add(stats.Range, units.Studs:format(cannon.MaxRange))
	end
	return lines
end

-- Model preview: seluruh kapal, atau hanya satu bagiannya. Mengembalikan salinan baru (boleh diubah).
function Catalog.model(item: any, wholeShip: boolean): Model?
	local folder = ReplicatedStorage:WaitForChild(ShopConfig.Preview.FolderName, 10)
	local ship = folder and folder:FindFirstChild(item.Ship)
	if not ship then
		return nil
	end
	if wholeShip then
		return ship:Clone() :: Model
	end
	local part = ship:FindFirstChild(item.Part)
	if not part then
		return nil
	end
	local model: Model
	if part:IsA("Model") then
		model = part:Clone()
	else
		model = Instance.new("Model")
		part:Clone().Parent = model
	end
	return model
end

return Catalog
