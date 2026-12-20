--!strict
-- Keadaan Fortress: terbengkalai sampai Beacon-nya menyala, lalu beroperasi. Sumbernya Attribute "Lit" di Model Fortress
-- (BeaconService). HP tembok & gerbang tidak ikut berubah.
--   FortRestore.observe(fortress, function(restored) ... end)   -- dipanggil sekarang dan setiap kali berubah
--   FortRestore.dress(fortress, restored)                       -- ganti hiasan modelnya
-- Model (generators/Fortress.luau): Fortress.Model > "Abandoned" (tampil saat terbengkalai; Folder "Skins" berisi
--   SurfaceAppearance berlumut tebal per bahan) dan "Tidy" (bendera, panji, lampu). Tanpa keduanya tidak ada yang diganti.

local FortRestore = {}

type Dress = {
	Abandoned: Instance,
	Tidy: Instance,
	Swaps: { { Part: BasePart, Clean: SurfaceAppearance, Wild: SurfaceAppearance } },
}

local dresses: { [Model]: Dress } = {}

function FortRestore.isRestored(fortress: Model): boolean
	return fortress:GetAttribute("Lit") == true
end

function FortRestore.observe(fortress: Model, callback: (restored: boolean) -> ())
	local last: boolean? = nil
	local function update()
		local restored = FortRestore.isRestored(fortress)
		if restored ~= last then
			last = restored
			callback(restored)
		end
	end
	fortress:GetAttributeChangedSignal("Lit"):Connect(update)
	update()
end

local function prepare(fortress: Model): Dress?
	local model = fortress:FindFirstChild("Model")
	local abandoned = model and model:FindFirstChild("Abandoned")
	local tidy = model and model:FindFirstChild("Tidy")
	if not model or not abandoned or not tidy then
		return nil
	end
	local dress: Dress = { Abandoned = abandoned, Tidy = tidy, Swaps = {} }
	local skins = abandoned:FindFirstChild("Skins")
	for _, part in model:GetDescendants() do
		local clean = if part:IsA("MeshPart") then part:FindFirstChildOfClass("SurfaceAppearance") else nil
		local material = part.Name:match("_(%w+)$") -- "<kelompok>_<bahan>"
		local skin = skins and material and skins:FindFirstChild(material)
		if clean and skin then
			table.insert(dress.Swaps, { Part = part :: BasePart, Clean = clean, Wild = skin:Clone() })
		end
	end
	dresses[fortress] = dress
	return dress
end

function FortRestore.dress(fortress: Model, restored: boolean)
	local dress = dresses[fortress] or prepare(fortress)
	if not dress then
		return
	end
	-- Parent nil, bukan Destroy: panel DEV bisa mengembalikannya.
	local model = fortress:FindFirstChild("Model")
	dress.Abandoned.Parent = if restored then nil else model
	dress.Tidy.Parent = if restored then model else nil
	for _, swap in dress.Swaps do
		swap.Clean.Parent = if restored then swap.Part else nil
		swap.Wild.Parent = if restored then nil else swap.Part
	end
end

return FortRestore
