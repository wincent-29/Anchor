--!strict
-- Player Class: identitas & gaya main PEMAIN (dimiliki permanen di profil, dipilih di Lobby / saat Staging).
-- Catatan istilah: "Role" HANYA untuk Ship Crew AI (peran AI di kapal), bukan untuk pemain.
-- Daftar lengkap & rencana class ada di vault/Content_Lists/Classes_and_Buffs.md.

return {
	-- Urutan tampil di UI (cycle tombol Class).
	Order = { "Deckhand" },
	-- Class yang dipakai pemain baru / jika class tersimpan tidak valid.
	DefaultClass = "Deckhand",

	Classes = {
		-- Class gratis pemula *(AI)*: generalis tanpa spesialisasi, semua kapasitas Bag standar.
		Deckhand = {
			DisplayName = "Deckhand",
			Description = "A reliable all-rounder. Can do a bit of everything aboard.",
			Theme = "Pirate",
			Tier = "Starter",
			Free = true, -- otomatis dimiliki semua pemain
			-- Pengali kapasitas Bag per resource (InventoryService). 1 = standar.
			BagCapacityMultiplier = { Wood = 1, Food = 1, Cannonball = 1, Bullet = 1 },
		},
	},
}
