--!strict
-- Generator ProceduralModel "FishboneDock": merakit 2 dermaga tulang ikan dari modul mesh di folder anak "Kit".
-- Cara mengatur: pilih Workspace.Lobby.Docks.FishboneDock di Studio, lalu ubah Attribute-nya di Properties.
-- Mesh tidak pernah ditarik: ukuran dibulatkan ke kelipatan modul, jumlah modulnya yang berubah.
-- BoatSlip, showcase, kolisi, dan lampu dihitung dari angka yang sama. Jangan mengedit isi "Generated" dengan tangan.
-- Salinan di repo: code/assets/generators/FishboneDock.luau (tidak di-sync Rojo, salin manual bila diubah).
--
-- Ruang lokal: origin = tengah tepi quay, Y 0 = permukaan lantai, laut ke arah -Z.

local kit = (script :: any).Kit

local MODULE = 5 -- panjang modul lantai terkecil; modul panjang = LONG
local LONG = 20
local PIER_WIDTHS = { 10, 14, 18, 22 } -- lebar yang punya modul
local FINGER_WIDTH = 8
local FIRST_FINGER_Z = 18 -- pusat cabang pertama dari tepi quay (memberi tempat showcase)
local END_LENGTH = 15 -- sisa jalur utama setelah baris terakhir
local POST_OVERHANG = 0.35 -- tiang berdiri sedikit di luar tepi lantai
local SHOWCASE_OFFSET = Vector3.new(3.5, 0, 10) -- dari tepi jalur utama & pusat cabang
local SLIP_SIZE = Vector3.new(12, 1, 40)
local SLIP_Y = -4.5 -- garis air
local SLIP_CLEARANCE = 8 -- pusat kapal dari tepi cabang
local PLATFORM_HALF = 20 -- separuh lebar panggung tinggi di tengah
local CHANNEL_GAP = 5 -- jarak haluan kapal sisi dalam ke panggung

local LIMITS = {
	PlotWidth = { 32, 102 },
	FingerLength = { 30, 80 },
	PlotsPerSide = { 1, 8 },
}

local function snap(value: number, step: number): number
	return math.floor(value / step + 0.5) * step
end

local function nearest(value: number, options: { number }): number
	local best = options[1]
	for _, option in options do
		if math.abs(option - value) < math.abs(best - value) then
			best = option
		end
	end
	return best
end

local function OnGenerate(params: any, target: Instance)
	-- Bila generator dipicu lagi saat masih berjalan, proses lama berhenti supaya modul tidak dobel.
	local runId = (target:GetAttribute("RunId") or 0) + 1
	target:SetAttribute("RunId", runId)
	target:ClearAllChildren()

	local a = params.Attributes
	local pierWidth = nearest(a.PierWidth, PIER_WIDTHS)
	local fingerLength = math.clamp(snap(a.FingerLength, MODULE), LIMITS.FingerLength[1], LIMITS.FingerLength[2])
	local plotWidth = math.clamp(a.PlotWidth, LIMITS.PlotWidth[1], LIMITS.PlotWidth[2])
	local rows = math.clamp(math.floor(a.PlotsPerSide + 0.5), LIMITS.PlotsPerSide[1], LIMITS.PlotsPerSide[2])
	local pitch = snap(plotWidth + FINGER_WIDTH, MODULE)
	local half = pierWidth / 2
	local pierLength = pitch * rows + END_LENGTH
	-- Dermaga tidak boleh menabrak panggung tinggi di tengah.
	local offset = math.max(a.DockOffset, PLATFORM_HALF + CHANNEL_GAP + fingerLength + half)

	local folder: Instance = target
	local function group(name: string): Model
		local model = Instance.new("Model")
		model.Name = name
		model.Parent = target
		return model
	end
	local function place(name: string, cf: CFrame, parent: Instance?)
		local module = kit[name]:Clone()
		module:PivotTo(cf)
		module.Parent = parent or folder
	end
	local function collider(name: string, size: Vector3, cf: CFrame, parent: Instance?): BasePart
		local part = Instance.new("Part")
		part.Name = name
		part.Anchored = true
		part.Transparency = 1
		part.CastShadow = false
		part.Material = Enum.Material.WoodPlanks -- untuk suara langkah
		part.Size = size
		part.CFrame = cf
		part.Parent = parent or folder
		return part
	end
	local function post(cf: CFrame, name: string?)
		place(name or "Post", cf)
		collider("Collider_Post", Vector3.new(2.1, 2.7, 2.1), cf * CFrame.new(0, 0.35, 0))
	end
	-- Lantai sepanjang `length` dari `start` ke arah -Z lokal.
	local function deck(start: CFrame, width: number, length: number)
		local z = 0
		while z < length - 0.01 do
			local size = if length - z >= LONG then LONG else MODULE
			place(`Deck_W{width}_L{size}`, start * CFrame.new(0, 0, -(z + size / 2)))
			z += size
		end
		place(`EndBeam_W{width}`, start * CFrame.new(0, 0, -length - 0.3))
		collider("Collider_Deck", Vector3.new(width, 1, length), start * CFrame.new(0, -0.5, -length / 2))
	end
	-- Posisi tiang sepanjang rentang, jaraknya dibuat rata mendekati `step`.
	local function spread(from: number, to: number, step: number): { number }
		local count = math.max(1, math.floor((to - from) / step + 0.5))
		local list = {}
		for i = 0, count do
			list[i + 1] = from + (to - from) * i / count
		end
		return list
	end

	local fingerPosts = spread(10, fingerLength - 1, 14.5)
	-- Papan naik kapal: di celah antar-tiang yang paling dekat dengan tengah kapal.
	local gangplankX = fingerLength / 2 - 3
	for i = 1, #fingerPosts - 1 do
		local middle = (fingerPosts[i] + fingerPosts[i + 1]) / 2
		if math.abs(gangplankX - middle) > 2.5 and gangplankX > fingerPosts[i] and gangplankX < fingerPosts[i + 1] then
			gangplankX = middle
		end
	end

	for dockIndex, dockSide in { -1, 1 } do
		local dock = group(if dockSide < 0 then "WestDock" else "EastDock")
		folder = dock
		local axis = CFrame.new(dockSide * offset, 0, 0)
		deck(axis, pierWidth, pierLength)

		for row = 1, rows do
			local z = -(FIRST_FINGER_Z + pitch * (row - 1))
			local nextZ = if row < rows then z - pitch + FIRST_FINGER_Z - 1 else -pierLength + 1
			for _, side in { -1, 1 } do
				folder = dock
				local outward = CFrame.Angles(0, if side > 0 then 0 else math.pi, 0) -- +X lokal = menjauhi jalur utama
				local edgeX = side * half
				local postX = side * (half + POST_OVERHANG)
				-- Urutan slip: per baris dari pangkal, sisi dalam (dekat panggung) lebih dulu, barat lalu timur.
				local inner = side ~= dockSide
				local slipIndex = (row - 1) * 4 + (if inner then 0 else 2) + dockIndex

				-- Tiang jalur utama; tiang sudut cabang diganti tiang lentera.
				if row == 1 then
					post(axis * CFrame.new(postX, 0, -1))
				end
				local line = spread(-(z - FINGER_WIDTH / 2 - 1.1), -nextZ, 13)
				for i, distance in line do
					local cf = axis * CFrame.new(postX, 0, -distance) * outward
					if i == 1 then
						post(cf, "LanternPost")
						local glass = collider("LanternGlass", Vector3.new(0.8, 1.2, 0.8), cf * CFrame.new(-2.4, 6.65, 0))
						glass.Material = Enum.Material.Neon
						glass.Color = Color3.fromRGB(205, 92, 24)
						glass.Transparency = 0
						glass.CanCollide = false
						glass.CanTouch = false
						glass.CanQuery = false
						local light = Instance.new("PointLight")
						light.Color = Color3.fromRGB(255, 175, 95)
						light.Range = 20
						light.Brightness = 0.35
						light.Shadows = false
						light.Parent = glass
					else
						post(cf)
					end
				end

				-- Cabang
				local finger = Instance.new("Model")
				finger.Name = `Finger{slipIndex}`
				finger.Parent = dock
				folder = finger
				local root = axis * CFrame.new(edgeX, 0, z)
				local along = root * CFrame.Angles(0, if side > 0 then -math.pi / 2 else math.pi / 2, 0)
				deck(along, FINGER_WIDTH, fingerLength)
				for _, distance in fingerPosts do
					for _, edge in { -1, 1 } do
						post(root * CFrame.new(side * distance, 0, edge * (FINGER_WIDTH / 2 + POST_OVERHANG)))
					end
				end
				local ladder = root * CFrame.new(side * (fingerLength + 0.85), 0, 0)
				place("Ladder", ladder)
				local truss = Instance.new("TrussPart")
				truss.Name = "LadderClimb"
				truss.Anchored = true
				truss.Transparency = 1
				truss.CastShadow = false
				truss.Size = Vector3.new(2, 10, 2)
				truss.CFrame = root * CFrame.new(side * (fingerLength + 1.6), -5, 0)
				truss.Parent = finger
				local plank = root * CFrame.new(side * gangplankX, 0, -5.1)
				place("Gangplank", plank)
				collider("Collider_Gangplank", Vector3.new(4, 0.3, 5), plank * CFrame.new(0, 0.2, 0) * CFrame.Angles(0.12, 0, 0))

				-- Slip kapal (kontrak PlotService)
				local slip = collider(
					`BoatSlip{slipIndex}`,
					SLIP_SIZE,
					along * CFrame.new(
						side * -(FINGER_WIDTH / 2 + SLIP_CLEARANCE),
						SLIP_Y,
						-fingerLength / 2
					),
					target
				)
				slip.CanCollide = false
				slip.CanTouch = false
				slip.CanQuery = false
				slip:SetAttribute("SlipIndex", slipIndex)
				slip:SetAttribute("Side", if side < 0 then "Left" else "Right")
				slip:AddTag("BoatSlip")

				-- Showcase pemilik (kontrak PlotShowcaseService)
				local showcase = group(`Showcase{slipIndex}`)
				folder = showcase
				local base = axis * CFrame.new(side * (half + SHOWCASE_OFFSET.X), 0, z + SHOWCASE_OFFSET.Z)
				local stand = base * outward
				place("ShowcaseStand", stand)
				place("EndBeam_W8", base * CFrame.new(0, 0, 6.2))
				post(base * CFrame.new(side * 3.7, 0, 6.1))
				local pad = collider("Pad", Vector3.new(7, 1, 12), stand * CFrame.new(0, -0.5, 0))
				showcase.PrimaryPart = pad
				collider(
					"StatsBoard",
					Vector3.new(6.6, 5.9, 0.1),
					stand * CFrame.new(2.2, 4.75, 1.13) * CFrame.Angles(0, math.pi / 2, 0)
				)
				collider(
					"MannequinSpot",
					Vector3.new(3.6, 0.7, 3.6),
					stand * CFrame.new(-0.1, 0.35, -3.9) * CFrame.Angles(0, math.pi / 2, 0)
				)
				collider("Collider_Board", Vector3.new(1, 8.6, 8.8), stand * CFrame.new(2.75, 4.3, 1.13))
				showcase:SetAttribute("SlipIndex", slipIndex)
				showcase:AddTag("PlotShowcase")
				params:Pause()
				if target:GetAttribute("RunId") ~= runId then
					return
				end
			end
		end

		-- Prop besar di ujung, jalur tengah tetap kosong.
		folder = dock
		local tip = axis * CFrame.new(0, 0, -pierLength)
		place("BarrelStack", tip * CFrame.new(-dockSide * (half - 3.4), 0, 3.4))
		collider("Collider_Cargo", Vector3.new(5.4, 4.6, 3.6), tip * CFrame.new(-dockSide * (half - 3.4), 2.3, 3.4))
		place("Crate", tip * CFrame.new(dockSide * (half - 2.6), 0, 3) * CFrame.Angles(0, 0.2, 0))
		collider("Collider_Cargo", Vector3.new(4, 4, 4), tip * CFrame.new(dockSide * (half - 2.6), 2, 3) * CFrame.Angles(0, 0.2, 0))
	end
end

return {
	Attributes = {
		PlotWidth = 42, -- air bersih antar-cabang (stud)
		FingerLength = 40, -- panjang cabang
		PierWidth = 14, -- lebar jalur utama: 10 / 14 / 18 / 22
		PlotsPerSide = 4, -- baris plot per sisi; total slip = nilai ini x 4
		DockOffset = 75, -- jarak sumbu tiap dermaga dari tengah pelabuhan
	},
	OnGenerate = OnGenerate,
}
