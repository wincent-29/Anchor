--!strict
-- Melepas pemain dari kursi di kapal yang bergerak (kemudi, meriam) tanpa terpental atau melompat.

local SeatExit = {}

-- Lepas las kursi begitu saja (pemain yang tidak berhak duduk, atau sebelum dipindah jauh).
function SeatExit.eject(seat: Instance)
	local weld = seat:FindFirstChild("SeatWeld")
	if weld then
		weld:Destroy()
	end
end

-- `hull` = lambung tempat kursi menempel; karakter mewarisi kecepatannya.
function SeatExit.leave(seat: Seat, hull: BasePart)
	local occupant = seat.Occupant
	if not occupant then
		return
	end
	local character = occupant.Parent
	local root = character and character:FindFirstChild("HumanoidRootPart")
	SeatExit.eject(seat)
	occupant.Sit = false
	if root and root:IsA("BasePart") then
		-- Samakan kecepatan karakter dengan kapal (Y = 0) agar berdiri mulus di dek.
		local velocity = hull:GetVelocityAtPosition(root.Position)
		root.AssemblyLinearVelocity = Vector3.new(velocity.X, 0, velocity.Z)
	end
end

return SeatExit
