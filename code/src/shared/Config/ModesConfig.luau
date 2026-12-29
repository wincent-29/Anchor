--!strict
-- Mode permainan.
-- GlobalTimerMinutes: lama sesi sampai Final Siege dimulai sendiri *(AI)*. Belum dibaca kode; dipakai saat Final Siege dibuat.
-- IslandQuota: jumlah pulau [I] per layer (indeks = nomor layer; layer 1 selalu Fortress = 0).
--   Sisa sel di cincin itu menjadi lautan kosong [~]. Final Island ikut dihitung di layer terluar.
--   Kuota disetujui user (2026-12-18).

local Modes = require(script.Parent.Balancing.Modes)

return {
	Order = { "Easy", "Medium", "Hard", "Extreme" },
	Modes = Modes.Modes,
}
