--!strict
-- Smuggler's Den, side quest "Double Cross": mantan penyelundup langsung ikut, lalu menunjukkan tiga gudang rekannya.
-- Urutan bebas; tiap gudang yang bersih langsung memberi peti. Gudang terakhir selalu dijaga bosnya, jadi petinya lebih mahal.

local QuestContext = require(script.Parent.QuestContext)
local SideRecruit = require(script.Parent.SideRecruit)

local BOSS = "Boss"

local SmugglerDoubleCross = {}

function SmugglerDoubleCross.start(ctx: QuestContext.Context)
	local config, text = ctx.Config.DoubleCross, ctx.Text.DoubleCross
	local names: { string } = config.Stashes
	local card = ctx:Card("DoubleCross", text.Title, 2)
	local looted: { [string]: boolean } = {}
	local count = 0
	local last: string? = nil -- gudang terakhir, setelah bosnya muncul

	local function remaining(): string?
		for _, name in names do
			if not looted[name] then
				return name
			end
		end
		return nil
	end
	local function refresh()
		local target = remaining()
		if not target then
			card:Done()
			return
		end
		card:Set({
			Step = if last then 2 else 1,
			Objective = if last then text.Boss else text.Clear,
			Progress = count,
			Goal = #names,
			Marker = ctx:Place(target).Position,
		})
	end
	local function isClear(name: string): boolean
		local dead, total = ctx:Count(name)
		if dead < total then
			return false
		elseif name ~= last then
			return true
		end
		local bossDead, bosses = ctx:Count(BOSS)
		return bossDead >= bosses
	end

	local check: () -> ()
	local function callBoss()
		local name = remaining()
		if not name then
			return
		end
		last = name
		local at = ctx:Place(name) * CFrame.new(config.BossOffset)
		ctx:AddGroup(BOSS, { { Id = BOSS, EnemyId = config.BossId, CFrame = at } })
		ctx:OnProgress(BOSS, check)
		ctx:Release(BOSS)
		ctx:Banner(text.BossComing)
	end
	check = function()
		for _, name in names do
			if not looted[name] and isClear(name) then
				looted[name] = true
				count += 1
				ctx:Chest(if name == last then config.LastChest else config.Chest, ctx:Place(name))
				ctx:Banner(if name == last then text.Finished else text.Looted)
				if count == #names - 1 then
					callBoss()
				end
			end
		end
		refresh()
	end

	SideRecruit.start(ctx, nil, refresh)
	for _, name in names do
		ctx:OnProgress(name, check)
	end
	ctx:OnSkip(function()
		local target = remaining()
		if not target then
			return false
		end
		if target == last then
			ctx:DefeatGroup(BOSS)
		end
		ctx:DefeatGroup(target)
		return true
	end)
end

return SmugglerDoubleCross
