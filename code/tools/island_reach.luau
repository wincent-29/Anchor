-- Pemeriksa jangkauan AI satu pulau. Jalankan di Server saat Play, sesudah showcase-nya dibuka (Island_SOP bagian 4).
-- Menyapu semua tempat yang bisa dipijak pemain (jalan, lompat, naik dari laut), lalu meminta jalur musuh yang asli
-- (tanpa lompat) ke sana. Hasil: titik yang bisa dipijak pemain tetapi tidak bisa dicapai musuh, diurut menurut tinggi. Wajar bersisa hanya
-- di dalam tiang Beacon dan di puncak batang palem.
local PREFAB, STEP, JUMP = "T1_Palms", 3, 7.4
local island = workspace.World.Showcase[PREFAB]
local ground = island.PrimaryPart
local top = ground.CFrame * CFrame.new(0, ground.Size.Y / 2, 0)
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include
params.FilterDescendantsInstances = { island.Layout, ground, island:FindFirstChild("Sea") }
params.RespectCanCollide = true
local nx, nz = math.floor((ground.Size.X / 2 + 24) / STEP), math.floor((ground.Size.Z / 2 + 24) / STEP)
local height = {}
local function key(i, j)
	return i * 1000 + j
end
for i = -nx, nx do
	for j = -nz, nz do
		local from = (top * CFrame.new(i * STEP, 90, j * STEP)).Position
		local hit = workspace:Raycast(from, Vector3.new(0, -100, 0), params)
		height[key(i, j)] = if hit then hit.Position.Y - top.Y else -4
	end
end
-- Tempat yang bisa didatangi pemain, mulai dari laut.
local seen, todo = {}, { { -nx, -nz } }
seen[key(-nx, -nz)] = true
while #todo > 0 do
	local cell = table.remove(todo)
	local h = height[key(cell[1], cell[2])]
	for _, d in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do
		local i, j = cell[1] + d[1], cell[2] + d[2]
		local k = key(i, j)
		if height[k] and not seen[k] and height[k] - h <= JUMP then
			seen[k] = true
			table.insert(todo, { i, j })
		end
	end
end
-- Lantai laut showcase tidak ada di peta asli: jangan sampai ikut menyambung jalur.
island.Sea.CanCollide = false
task.wait(2)
-- Titik yang menempel dinding dicoba dari sekelilingnya, sama dengan Enemies/Route.
local NUDGES =
	{ Vector3.zero, Vector3.new(3, 0, 0), Vector3.new(-3, 0, 0), Vector3.new(0, 0, 3), Vector3.new(0, 0, -3) }
local start = (top * CFrame.new(-14, 1, -55)).Position
local bad, land, high, running = {}, 0, 0, 0
for i = -nx, nx do
	for j = -nz, nz do
		local k = key(i, j)
		local h = height[k]
		if h > -3.9 and not seen[k] then
			high += 1
		elseif h > -3.9 then
			land += 1
			running += 1
			task.spawn(function()
				local path = game:GetService("PathfindingService")
					:CreatePath({ AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false })
				local goal = (top * CFrame.new(i * STEP, h + 1, j * STEP)).Position
				local ok = false
				for _, nudge in NUDGES do
					path:ComputeAsync(start, goal + nudge)
					local points = path:GetWaypoints()
					local last = points[#points]
					if
						path.Status == Enum.PathStatus.Success
						and (last.Position - goal).Magnitude <= 5
						and math.abs(last.Position.Y - goal.Y) < 3.5
					then
						ok = true
						break
					end
				end
				if not ok then
					table.insert(bad, { i * STEP, j * STEP, h })
				end
				running -= 1
			end)
			if running > 60 then
				task.wait()
			end
		end
	end
end
while running > 0 do
	task.wait()
end
island.Sea.CanCollide = true
table.sort(bad, function(a, b)
	return if a[3] ~= b[3] then a[3] < b[3] else a[1] < b[1]
end)
local lines = {}
for _, b in bad do
	table.insert(lines, string.format("%d,%d,%.1f", b[1], b[2], b[3]))
end
return `bisa dipijak {land}, tak terjangkau AI {#bad}, puncak yang tak bisa dipijak siapa pun {high}\n`
	.. table.concat(lines, " ")
