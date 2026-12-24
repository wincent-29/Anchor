--!strict
-- Bagian bersama tempat yang punya layout (Config/Plans) DAN model final: Fortress & pulau.
--   addCore(part, ramp, core, parent, cliff?) : balok jadi kolisi tak terlihat + inti kecil yang terlihat di dalam mesh, supaya
--     kamera tidak menembusnya. Inti tidak boleh sebidang dengan mesh (dicek source/*.py saat ekspor).
--   decorate(entries, holders, top, parent) : menyebar tanaman dari Plan.Decor; `holders` = tempat mencari cetakannya.

export type Core = { Color: Color3, Inset: number, MinSize: number, RampDrop: number, Hidden: { [string]: boolean } }
export type Cliff = { Inset: number, Drop: number, NeckInset: number, NeckColor: Color3 }
export type Decor = { Name: string, Position: Vector3, Yaw: number?, Scale: number? }

local PlanCore = {}

function PlanCore.hide(part: BasePart)
	part.Transparency = 1
	part.CastShadow = false
end

function PlanCore.addCore(part: BasePart, ramp: boolean, core: Core, parent: Instance, cliff: Cliff?)
	PlanCore.hide(part)
	local size = part.Size
	if math.min(size.X, size.Y, size.Z) < core.MinSize then
		return
	end
	local copy = part:Clone()
	copy:ClearAllChildren()
	copy.Name = "Core"
	copy.Color = core.Color
	copy.Transparency = 0
	local inset = Vector3.one * core.Inset * 2
	if ramp then -- undakan mesh berongga: intinya diturunkan, bukan dipendekkan
		copy.Size = size - Vector3.new(inset.X, 0, 0)
		copy.CFrame -= Vector3.yAxis * core.RampDrop
	elseif cliff then -- puncaknya diturunkan supaya tidak mengintip di bawah bibir rumput
		copy.Size = size - Vector3.new(cliff.Inset * 2, cliff.Drop, cliff.Inset * 2)
		copy.CFrame -= Vector3.yAxis * cliff.Drop / 2
		local neck = copy:Clone() -- tepat di atas intinya, puncaknya terbenam di pelat rumput
		neck.Name = "Neck"
		neck.Color = cliff.NeckColor
		neck.CastShadow = false
		neck.Size = Vector3.new(size.X - cliff.NeckInset * 2, cliff.Drop - 0.5, size.Z - cliff.NeckInset * 2)
		neck.CFrame = part.CFrame * CFrame.new(0, (size.Y - neck.Size.Y) / 2 - 0.7, 0)
		neck.Parent = parent
	else
		copy.Size = size - inset
	end
	copy.Parent = parent
end

function PlanCore.decorate(entries: { Decor }, holders: { Instance }, top: CFrame, parent: Instance)
	for _, entry in entries do
		local template: Instance? = nil
		for _, holder in holders do
			template = template or holder:FindFirstChild(entry.Name)
		end
		if template and template:IsA("Model") then
			local copy = template:Clone()
			copy:ScaleTo(entry.Scale or 1)
			copy:PivotTo(top * CFrame.new(entry.Position) * CFrame.Angles(0, math.rad(entry.Yaw or 0), 0))
			copy.Parent = parent
		end
	end
end

return PlanCore
