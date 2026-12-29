--!strict
-- Keadaan bidik pemain lokal, diisi AimController dan dibaca WeaponController (titik bidik & crosshair).

local AimState = {}

AimState.Locked = false -- shiftlock menyala: bidikan selalu dari tengah layar
AimState.FreeCamera = false -- alat uji (panel DEV): tanpa shiftlock, badan tidak ikut kamera; berlaku untuk semua senjata

return AimState
