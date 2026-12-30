--!strict
-- Tekstur Beam & partikel baru disiapkan saat pertama digambar (PreloadAsync saja tidak cukup), jadi efek pertama tampil
-- tanpa gambarnya. Di sini tiap gambar digambar sangat kecil di depan kamera sejak awal, sebagai partikel dan Beam.
--   Warm.images({ "rbxassetid://...", ... })     panggil sekali saat modul efeknya dimuat; tidak menunggu

local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Fx = require(script.Parent.Fx)

local SIZE = 0.02
local TRANSPARENCY = 0.95
local DISTANCE = 4
local SECONDS = 15

local Warm = {}

local function point(): Attachment
	local attachment = Instance.new("Attachment")
	attachment.Name = "Vfx"
	attachment.Parent = Workspace.Terrain
	return attachment
end

local function run(images: { string })
	local from, to = point(), point()
	for _, image in images do
		local emitter = Fx.emitter(from, {
			Texture = image,
			Size = NumberSequence.new(SIZE),
			Transparency = NumberSequence.new(TRANSPARENCY),
			Lifetime = NumberRange.new(0.5),
			Speed = NumberRange.new(0),
			LockedToPart = true,
		})
		emitter.Rate = 4
		emitter.Enabled = true
		local beam = Instance.new("Beam")
		beam.Attachment0, beam.Attachment1 = from, to
		beam.Texture = image
		beam.Width0, beam.Width1 = SIZE, SIZE
		beam.Transparency = NumberSequence.new(TRANSPARENCY)
		beam.FaceCamera = true
		beam.Parent = from
	end
	local started = os.clock()
	while os.clock() - started < SECONDS do
		local camera = Workspace.CurrentCamera
		if camera then
			from.WorldCFrame = camera.CFrame * CFrame.new(0, 0, -DISTANCE)
			to.WorldCFrame = from.WorldCFrame * CFrame.new(SIZE, 0, 0)
		end
		RunService.RenderStepped:Wait()
	end
	from:Destroy()
	to:Destroy()
end

function Warm.images(images: { string })
	task.spawn(run, images)
end

return Warm
