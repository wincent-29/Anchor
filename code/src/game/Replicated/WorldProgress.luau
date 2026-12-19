--!strict
-- Progres dunia yang dibaca server & klien. Ditulis BeaconService.

local Workspace = game:GetService("Workspace")

local WorldProgress = {}

-- Layer terluar yang sudah terbuka.
function WorldProgress.unlockedLayer(): number
	return (Workspace:GetAttribute("UnlockedLayer") or 1) :: number
end

return WorldProgress
