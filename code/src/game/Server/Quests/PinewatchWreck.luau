--!strict
-- Pinewatch Fort: Man o' War ketiga meluncur dan kandas di pantai utara, lalu bangkainya tinggal di sana. Hanya gambar: semua
-- bagiannya tanpa tabrakan & tidak terkena peluru, jadi tidak pernah menjepit pemain atau kapal. Tanpa modelnya, langsung selesai.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local AssetStore = require(ReplicatedStorage.Shared.Utils.AssetStore)
local QuestContext = require(script.Parent.QuestContext)

local PinewatchWreck = {}

-- Contoh pulau sudah memajang kapal kandas yang sama.
local function alreadyShown(ctx: QuestContext.Context, position: Vector3): boolean
	local wreck = ctx.Config.Wreck
	for _, child in ctx.Island:GetChildren() do
		if
			child:IsA("Model")
			and child.Name == wreck.Asset
			and (child:GetPivot().Position - position).Magnitude <= wreck.SameSpot
		then
			return true
		end
	end
	return false
end

-- `onLanded` dipanggil sekali setelah kapalnya diam di pantai.
function PinewatchWreck.run(ctx: QuestContext.Context, onLanded: () -> ())
	local wreck = ctx.Config.Wreck
	local upright = ctx:At(wreck.Position) * CFrame.Angles(0, math.rad(wreck.Yaw), 0)
	local final = upright * CFrame.Angles(math.rad(wreck.Pitch), 0, 0)
	local template = AssetStore.find("EnemyShips", wreck.Asset)
	local hull: BasePart? = nil
	if template and template:IsA("Model") and not alreadyShown(ctx, final.Position) then
		local model = template:Clone()
		model.Name = "WarshipWreck"
		hull = model.PrimaryPart
		for _, part in model:GetDescendants() do
			if part:IsA("BasePart") then
				part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
				part.Anchored = part == hull -- bagian lain dilas ke Hull dan ikut bergerak
			end
		end
		if hull then
			model:PivotTo(upright * CFrame.new(wreck.SlideFrom))
			model.Parent = ctx:Folder()
		else
			model:Destroy()
		end
	end
	if not hull then
		ctx:Delay(wreck.Land, onLanded)
		return
	end
	ctx:Tween(hull, TweenInfo.new(wreck.Seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { CFrame = final })
	ctx:Delay(wreck.Seconds + wreck.Land, onLanded)
end

return PinewatchWreck
