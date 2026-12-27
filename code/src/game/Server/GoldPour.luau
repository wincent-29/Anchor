--!strict
-- Menuang Gold sedikit demi sedikit selama prompt ditahan (bangunan Fortress, perbaikan armada).
--   GoldPour.bind(prompt, interval, function(player) ... return true end)
-- `step` = satu tuangan; false = selesai atau tidak bisa dilanjutkan. Step wajib memvalidasi pemain & membayar sendiri.
-- Satu pemain hanya bisa menuang di satu tempat.

local Players = game:GetService("Players")

local GoldPour = {}

local pouring: { [Player]: ProximityPrompt } = {}

function GoldPour.bind(prompt: ProximityPrompt, interval: number, step: (player: Player) -> boolean)
	prompt.Triggered:Connect(function(player)
		if pouring[player] then
			return
		end
		pouring[player] = prompt
		while pouring[player] == prompt and step(player) do
			task.wait(interval)
		end
		if pouring[player] == prompt then
			pouring[player] = nil
		end
	end)
	prompt.TriggerEnded:Connect(function(player)
		if pouring[player] == prompt then
			pouring[player] = nil
		end
	end)
end

Players.PlayerRemoving:Connect(function(player)
	pouring[player] = nil
end)

return GoldPour
