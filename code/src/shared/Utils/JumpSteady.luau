--!strict
-- Menahan jarak kamera selama pemain lokal melompat. Kepala yang naik-turun melewati tepi atap / geladak membuat penghalang
-- kamera muncul & hilang dalam beberapa bingkai; tanpa ini kamera tersentak maju-mundur di setiap lompatan.
-- Dipakai CameraCollision & kamera dek bawah (HoldController). Angka: CameraConfig.Jump.
--   local steady = JumpSteady.new()
--   local target = steady:filter(used, wanted, dt)   -- tarikan kamera yang dipakai (studs, makin besar makin dekat)
--   JumpSteady.jumping()                             -- pemain lokal sedang melompat

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Jump = require(ReplicatedStorage.Shared.Config).Camera.Jump

local JumpSteady = {}
JumpSteady.__index = JumpSteady

type Data = { _blocked: number }
export type JumpSteady = typeof(setmetatable({} :: Data, JumpSteady))

local airSince: number? = nil

-- Sedang melompat; jatuh lebih lama dari HoldTime dianggap bukan lompatan lagi.
function JumpSteady.jumping(): boolean
	local character = Players.LocalPlayer.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local state = if humanoid then humanoid:GetState() else nil
	if state ~= Enum.HumanoidStateType.Jumping and state ~= Enum.HumanoidStateType.Freefall then
		airSince = nil
		return false
	end
	local since = airSince or os.clock()
	airSince = since
	return os.clock() - since < Jump.HoldTime
end

function JumpSteady.new(): JumpSteady
	return setmetatable({ _blocked = 0 } :: Data, JumpSteady)
end

-- Di tanah = `wanted` apa adanya. Di udara = tarikan saat lepas landas, kecuali pandangannya terhalang terus-menerus.
function JumpSteady.filter(self: JumpSteady, used: number, wanted: number, dt: number): number
	if not JumpSteady.jumping() then
		self._blocked = 0
		return wanted
	end
	self._blocked = if wanted > used then self._blocked + dt else 0
	return if self._blocked > Jump.Patience then wanted else used
end

return JumpSteady
