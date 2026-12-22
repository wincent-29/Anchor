--!strict
-- ShipRing: dinding tak terlihat mengikuti pagar kapal (Part "Collider_Rail" & "Collider_Stern"), dari pagar ke atas.
-- Kapal baru cukup punya collider pagar dengan nama yang sama, sambung-menyambung mengelilingi dek.

local RAIL_NAMES = { Collider_Rail = true, Collider_Stern = true }

export type Door = { Side: number, MinZ: number, MaxZ: number } -- ruang lokal kapal; Side = tanda sumbu X

local ShipRing = {}

-- Memanggil `wall(size, cframe)` untuk setiap potong dinding. Bagian pagar di `door` dilewati (ditutup pintu slip).
function ShipRing.build(ship: Model, frame: CFrame, door: Door, height: number, wall: (Vector3, CFrame) -> ())
	for _, rail in ship:GetDescendants() do
		if not rail:IsA("BasePart") or not RAIL_NAMES[rail.Name] then
			continue
		end
		-- Sumbu memanjang pagar, ditulis sebagai titik awal -> akhir di ruang lokal kapal.
		local alongX = rail.Size.X > rail.Size.Z
		local length = if alongX then rail.Size.X else rail.Size.Z
		local axis = if alongX then Vector3.xAxis else Vector3.zAxis
		local bottom = -rail.Size.Y / 2
		local function add(from: number, to: number) -- 0..1 sepanjang pagar
			if to <= from then
				return
			end
			local size = if alongX
				then Vector3.new(length * (to - from), height, rail.Size.Z)
				else Vector3.new(rail.Size.X, height, length * (to - from))
			local offset = axis * length * ((from + to) / 2 - 0.5) + Vector3.new(0, bottom + height / 2, 0)
			wall(size, rail.CFrame * CFrame.new(offset))
		end

		local a = frame:PointToObjectSpace(rail.CFrame:PointToWorldSpace(-axis * length / 2))
		local b = frame:PointToObjectSpace(rail.CFrame:PointToWorldSpace(axis * length / 2))
		local run = b.Z - a.Z
		if alongX or math.sign(a.X + b.X) ~= door.Side or math.abs(run) < 0.01 then
			add(0, 1)
			continue
		end
		local first = math.clamp((door.MinZ - a.Z) / run, 0, 1)
		local last = math.clamp((door.MaxZ - a.Z) / run, 0, 1)
		add(0, math.min(first, last))
		add(math.max(first, last), 1)
	end
end

return ShipRing
