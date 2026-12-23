--!strict
-- Pembuat ProximityPrompt (server & klien). Cukup isi properti yang berbeda dari bawaan:
--   Prompts.create(part, { Name = "OpenPrompt", ActionText = "Open", ObjectText = "Crate",
--     HoldDuration = 0.35, MaxActivationDistance = 9 }, function(player) ... end)
-- Bawaan: tanpa ditahan, tembus halangan, tombol E / ButtonX. Server tetap wajib memvalidasi pemain & jaraknya
-- (game: Interaction.canUse). Semua aksi memakai tombol yang sama (keputusan user 2026-12-23): jangan mengisi
-- KeyboardKeyCode. Yang berdekatan dipilih PromptFocusController (Main Game) lewat Tag di bawah.

local CollectionService = game:GetService("CollectionService")

local Prompts = {}

Prompts.Tag = "ActionPrompt"

function Prompts.create(
	parent: Instance,
	props: { [string]: any },
	onTriggered: ((player: Player) -> ())?
): ProximityPrompt
	local prompt = Instance.new("ProximityPrompt")
	prompt.RequiresLineOfSight = false
	for key, value in props do
		(prompt :: any)[key] = value
	end
	if onTriggered then
		prompt.Triggered:Connect(onTriggered)
	end
	CollectionService:AddTag(prompt, Prompts.Tag)
	prompt.Parent = parent
	return prompt
end

return Prompts
