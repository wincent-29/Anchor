--!strict
-- Multiplayer Scaling: loot, musuh, & kekuatan Aggressive Wave menurut ukuran kru (vault Architecture/Dynamic_Algorithms 3.2).
-- Kru 1 orang = angka dasar di Config lain. Rumus: Server/CrewScaling. Semua angka awal *(AI)*.

return {
	-- Tambahan untuk SETIAP pemain setelah yang pertama (linear). 0.25 = +25% per pemain, jadi 4 pemain = +75%.
	PerExtraPlayer = {
		Tools = 0.5, -- jumlah tool rata-rata per pulau (keputusan user 2026-12-22)
		TreasureTier = 0.2, -- peluang peti naik 1 tier; lewat dari 1 = pasti naik 1, sisanya peluang naik lagi
		Resources = 0.08, -- isi container, jatuhan musuh, dan puing kapal

		-- Musuh sengaja naik tipis (keputusan user: perubahan minimal). Kapal Aggressive Wave tidak ikut: punya CrewFactor.
		EnemyCount = 0.05, -- jumlah musuh darat per pulau & kapal Roaming per layer
		EnemyHealth = 0.05, -- HP musuh, dikunci saat dibuat. 4 pemain: Skeleton Layer 2 tetap kalah oleh 2 tembakan Flintlock
	},

	-- Kebutuhan Cannonball & Wood di kekuatan Aggressive Wave tidak punya angka sendiri:
	-- otomatis naik sebesar Resources di atas, supaya loot tambahan tidak menghukum kru besar.
}
