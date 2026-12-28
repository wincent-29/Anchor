--!strict
-- Guard tanpa quest (pulau dengan satu guard, keputusan user): diajak bicara = langsung ikut. Config: Recruit = GuardId.
--   SideRecruit.start(ctx, _, onJoin?) ; onJoin dipanggil saat ia ikut (dipakai pulau yang guard-nya memberi side quest)

local QuestContext = require(script.Parent.QuestContext)

local SideRecruit = {}

function SideRecruit.start(ctx: QuestContext.Context, _: any, onJoin: (() -> ())?)
	local guard = ctx:Guard(ctx.Config.Recruit)
	local joined = false
	guard:OnTalk(function()
		if joined then
			return
		end
		joined = true
		guard:Say(ctx.Text.Recruit)
		guard:Recruit()
		if onJoin then
			onJoin()
		end
	end)
	ctx:OnSkip(function(player)
		if joined then
			return false
		end
		guard:Talk(player)
		return true
	end)
end

return SideRecruit
