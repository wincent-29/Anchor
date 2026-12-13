--!strict
-- Hitungan tumpukan (stack) item di tempat penyimpanan berslot. Dipakai server (kapasitas) & klien (tampilan).

-- Tempat penyimpanan yang bisa ikut transfer (Bag, stok kapal, container). Diisi service masing-masing.
export type Endpoint = {
	get: (resource: string) -> number,
	room: (resource: string) -> number, -- jumlah yang masih muat
	change: (resource: string, delta: number) -> (),
}

local Stacks = {}

function Stacks.count(amount: number, stackSize: number): number
	return math.ceil(amount / stackSize)
end

-- Sisa ruang untuk `resource`. `maxStacks` = batas tumpukan per resource (nil = sebanyak slot kosong).
function Stacks.room(
	amounts: { [string]: number },
	resource: string,
	stackSize: (resource: string) -> number,
	slots: number,
	maxStacks: number?
): number
	local free = slots
	for other, amount in amounts do
		if other ~= resource and amount > 0 then
			free -= Stacks.count(amount, stackSize(other))
		end
	end
	local size = stackSize(resource)
	return math.max(math.min(free, maxStacks or free) * size - (amounts[resource] or 0), 0)
end

-- Pecah jumlah menjadi isi tiap slot: 120 dengan stack 50 -> { 50, 50, 20 }.
function Stacks.split(amount: number, stackSize: number): { number }
	local result: { number } = {}
	while amount > 0 and stackSize > 0 do
		table.insert(result, math.min(amount, stackSize))
		amount -= stackSize
	end
	return result
end

return Stacks
