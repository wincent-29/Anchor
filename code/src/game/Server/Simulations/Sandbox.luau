--!strict
-- Salinan Config untuk simulasi. Config asli dibekukan dan tidak pernah disentuh, jadi game tidak terpengaruh.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local SimTypes = require(script.Parent.SimTypes)

export type Field = { Path: string, Label: string, Default: number, Min: number, Max: number }

local Sandbox = {}

local keysOf: { [string]: { any } } = {} -- [Path] = kunci-kunci menuju angkanya
local fieldOf: { [string]: Field } = {}

-- Urutan yang enak dibaca: mode dari mudah ke sulit, resource sesuai urutan panel, sisanya menurut abjad.
local function rank(key: any): (number, any)
	if type(key) == "number" then
		return 0, key
	end
	local index = table.find(Config.Modes.Order, key) or table.find(Config.Resources.Order, key)
	return if index then 1 else 2, index or key
end

local function sortedKeys(parent: any): { any }
	local keys = {}
	for key in parent do
		table.insert(keys, key)
	end
	table.sort(keys, function(a, b)
		local groupA, orderA = rank(a)
		local groupB, orderB = rank(b)
		if groupA ~= groupB then
			return groupA < groupB
		end
		return orderA < orderB
	end)
	return keys
end

local function labelOf(key: any, value: any, numberLabel: string?): string
	if type(value) == "table" and type(value.Resource) == "string" then
		return value.Resource -- baris tabel loot
	end
	return if type(key) == "number" then string.format(numberLabel or "%d", key) else key
end

local function with(list: { any }, value: any): { any }
	local copy = table.clone(list)
	table.insert(copy, value)
	return copy
end

-- Semua angka di bawah section.Path.
function Sandbox.fields(section: SimTypes.Section): { Field }
	local fields: { Field } = {}

	local function register(keys: { any }, labels: { string }, value: number)
		local parts: { string } = {}
		for _, key in keys do
			table.insert(parts, tostring(key))
		end
		local path = table.concat(parts, ".")
		local field: Field = {
			Path = path,
			Label = table.concat(labels, " > "),
			Default = value,
			Min = section.Min,
			Max = section.Max,
		}
		keysOf[path], fieldOf[path] = keys, field
		table.insert(fields, field)
	end

	local function walk(parent: any, parentKeys: { any }, parentLabels: { string })
		for _, key in sortedKeys(parent) do
			if section.Skip and table.find(section.Skip, key) then
				continue
			end
			local value = parent[key]
			local keys = with(parentKeys, key)
			local labels = with(parentLabels, labelOf(key, value, section.NumberLabel))
			if type(value) == "table" then
				walk(value, keys, labels)
			elseif type(value) == "number" and (not section.Only or table.find(section.Only, key)) then
				register(keys, labels, value)
			end
		end
	end

	local root: any = Config
	local rootKeys: { any } = string.split(section.Path, ".")
	for _, key in rootKeys do
		root = root[key]
	end
	walk(root, rootKeys, {})
	return fields
end

local function deepCopy(value: any): any
	if type(value) ~= "table" then
		return value
	end
	local copy = {}
	for key, child in value do
		copy[key] = deepCopy(child)
	end
	return copy
end

-- Config dengan angka percobaan { [Path] = angka }. Path yang tidak terdaftar diabaikan; angka dijepit ke batasnya.
function Sandbox.create(changes: { [string]: number }): any
	local config: any = table.clone(Config :: any)
	local copied: { [string]: boolean } = {}
	for path, value in changes do
		local keys = keysOf[path]
		if not keys then
			continue
		end
		if not copied[keys[1]] then
			copied[keys[1]] = true
			config[keys[1]] = deepCopy(config[keys[1]])
		end
		local parent = config
		for index = 1, #keys - 1 do
			parent = parent[keys[index]]
		end
		parent[keys[#keys]] = math.clamp(value, fieldOf[path].Min, fieldOf[path].Max)
	end
	return config
end

return Sandbox
