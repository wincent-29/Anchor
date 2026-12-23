--!strict
-- Membuat geseran user di Workspace.Design langsung terpakai saat bermain, tanpa menunggu ditulis ke repo.
-- Dipanggil Config sebelum Config lain dibaca. Server: baca Workspace.Design, ubah tabel Plan, lalu buang layout-nya dari
-- dunia. Klien: menerapkan selisih yang sama lewat StringValue ReplicatedStorage.LivePlans.
-- Balok yang berubah membuat `plan.Edited = true`. Pulau berpotongan (Pieces) tetap memakai modelnya; Fortress & model yang
-- menyatu tampil polos sampai modelnya dibuat ulang (FortressLayout & IslandLayout). Tanpa Workspace.Design (mis. Lobby) tidak ada yang berubah.

local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local PlanRead = require(script.Parent.PlanRead)

local CARRIER = "LivePlans"
local CLIENT_WAIT = 20 -- detik

local LivePlans = {}

local function readDesign(plans: { [string]: any }): { [string]: PlanRead.Change }
	local changes = {}
	local root = Workspace:FindFirstChild("Design")
	if not root then
		return changes
	end
	for name, plan in plans do
		local design = root:FindFirstChild(name)
		if not design then
			continue
		end
		if design:GetAttribute("PlanStamp") ~= PlanRead.stamp(plan) then
			warn(
				`[Design] {name}: data di repo sudah berganti, layout di Studio diabaikan. Minta agen menampilkan ulang.`
			)
			continue
		end
		local ok, change, lines, warnings = pcall(PlanRead.compare, design, plan)
		if not ok then
			warn(`[Design] {name}: layout tidak terbaca, data repo yang dipakai. {change}`)
			continue
		end
		for _, text in warnings do
			warn(`[Design] {name}: {text}`)
		end
		if #lines > 0 then
			changes[name] = change
			print(`[Design] {name}: {#lines} geseran dari Studio dipakai`)
		end
	end
	root:Destroy()
	return changes
end

local function carrier(plans: { [string]: any }): StringValue?
	local existing = ReplicatedStorage:FindFirstChild(CARRIER)
	if existing then
		return existing :: StringValue
	end
	if not RunService:IsServer() then
		return ReplicatedStorage:WaitForChild(CARRIER, CLIENT_WAIT) :: StringValue?
	end
	local created = Instance.new("StringValue")
	created.Name = CARRIER
	created.Value = HttpService:JSONEncode(readDesign(plans))
	created.Parent = ReplicatedStorage
	return created
end

-- `folder` = Config.Plans; nama layout = nama modul tanpa "Plan".
function LivePlans.apply(folder: Instance)
	if not RunService:IsRunning() then
		return -- mode Edit: DesignTools butuh data aslinya
	end
	local plans = {}
	for _, module in folder:GetChildren() do
		plans[(module.Name:gsub("Plan$", ""))] = (require :: any)(module)
	end
	local source = carrier(plans)
	if not source then
		warn("[Design] LivePlans tidak sampai ke klien")
		return
	end
	for name, change in HttpService:JSONDecode(source.Value) do
		PlanRead.patch(plans[name], change)
		plans[name].Edited = change.Blocks ~= nil
	end
end

return LivePlans
