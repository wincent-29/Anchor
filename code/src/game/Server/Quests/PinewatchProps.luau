--!strict
-- Pinewatch Fort: benda yang bergerak di dalam benteng. Lonceng alarm yang berayun dan dua gerbang jeruji halaman Beacon.
-- Mesh & balok gerbang dibuat dalam keadaan terbuka (terangkat); tertutup = turun sejauh Config Gate.Drop.

local QuestContext = require(script.Parent.QuestContext)

local PinewatchProps = {}

function PinewatchProps.ringBell(ctx: QuestContext.Context)
	local bell = ctx.Config.Bell
	local frame = ctx:BlockNear("BellFrame", bell.Frame)
	if not frame then
		return
	end
	local pivot = frame.CFrame * CFrame.new(0, bell.PivotHeight - frame.Size.Y / 2, 0)
	local info = TweenInfo.new(bell.Seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, bell.Swings, true)
	for _, part in ctx:Meshes(bell.Mesh) do
		local swung = pivot * CFrame.Angles(math.rad(bell.SwingDegrees), 0, 0) * pivot:ToObjectSpace(part.CFrame)
		ctx:Tween(part, info, { CFrame = swung })
	end
end

-- Tutup gerbang sekarang juga. Hasilnya fungsi pembuka (aman dipanggil berulang).
function PinewatchProps.closeGates(ctx: QuestContext.Context): () -> ()
	local gate = ctx.Config.Gate
	local moving: { [BasePart]: CFrame } = {}
	local walls: { BasePart } = {}
	local drop = Vector3.yAxis * gate.Drop
	for _, entry in ctx.Config.Gates do
		local parts = ctx:Meshes(entry.Mesh)
		local block = ctx:BlockNear("Portcullis", entry.Block)
		if block then
			-- Baloknya hanya setinggi 3,4 stud, jadi jalannya ditutup dinding tak terlihat setinggi bukaannya.
			local wall = Instance.new("Part")
			wall.Name = "GateWall"
			wall.Anchored = true
			wall.Transparency = 1
			wall.CastShadow = false
			wall.CanTouch = false
			wall.Size = Vector3.new(block.Size.X, gate.WallHeight, block.Size.Z)
			wall.CFrame = block.CFrame * CFrame.new(0, (gate.WallHeight - block.Size.Y) / 2 - gate.Drop, 0)
			wall.Parent = ctx:Folder()
			table.insert(walls, wall)
			table.insert(parts, block)
		end
		for _, part in parts do
			ctx:Keep(part)
			moving[part] = part.CFrame
			part.CFrame -= drop
		end
	end
	local opened = false
	return function()
		if opened then
			return
		end
		opened = true
		local info = TweenInfo.new(gate.OpenSeconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
		for part, original in moving do
			ctx:Tween(part, info, { CFrame = original })
		end
		ctx:Delay(gate.OpenSeconds * 0.6, function()
			for _, wall in walls do
				wall:Destroy()
			end
		end)
	end
end

return PinewatchProps
