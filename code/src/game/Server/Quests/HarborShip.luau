--!strict
-- Abandoned Harbor, side quest kapal Drowned yang bersandar (ide user): masuk lewat lubang muat, basmi isinya, kalahkan
-- kaptennya, lalu gudang curiannya terbuka: bahan jauh lebih banyak dari biasanya + satu peti di kabin.
-- Jumlah hadiahnya *(AI)*, belum ditentukan user: Config HarborShip.Loot.

local ContainerService = require(script.Parent.Parent.Services.ContainerService)
local QuestContext = require(script.Parent.QuestContext)

local CREW, CAPTAIN = "ShipCrew", "ShipCaptain"

local HarborShip = {}

function HarborShip.start(ctx: QuestContext.Context)
	local config, text = ctx.Config.Ship, ctx.Text.Ship
	local card = ctx:Card("Ship", text.Title, 2)
	local shown, done = false, false
	local entrance = ctx:Spot("ShipEnemy", config.EntranceSpot).Position
	local cabin = ctx:Spot("ShipBoss", config.CaptainSpot).Position

	local function refresh()
		if not shown or done then
			return
		end
		local dead, total = ctx:Count(CREW)
		if dead < total then
			card:Set({ Step = 1, Objective = text.Crew, Progress = dead, Goal = total, Marker = entrance })
		else
			card:Set({ Step = 2, Objective = text.Captain, Marker = cabin })
		end
	end
	local function check()
		shown = true
		local dead, total = ctx:Count(CREW)
		local captains, all = ctx:Count(CAPTAIN)
		if done or dead < total or captains < all then
			refresh()
			return
		end
		done = true
		for _, name in config.Loot.Crates do
			local crate =
				ContainerService:Spawn(config.Loot.Kind, ctx:Spot("ShipLoot", name), config.Loot.Multiplier, true)
			ctx:Add(function()
				ContainerService:Remove(crate)
			end)
		end
		ctx:Chest(config.Loot.Chest, ctx:Spot("ShipLoot", config.Loot.ChestSpot))
		ctx:Banner(text.Finished)
		card:Done()
	end

	ctx:OnProgress(CREW, check)
	ctx:OnProgress(CAPTAIN, check)
	ctx:Every(1, function()
		if not shown and #ctx:Nearby(entrance, config.NoticeDistance) > 0 then
			shown = true
			refresh()
		end
	end)
	ctx:OnSkip(function()
		if done then
			return false
		end
		local dead, total = ctx:Count(CREW)
		ctx:DefeatGroup(if dead < total then CREW else CAPTAIN)
		return true
	end)
end

return HarborShip
