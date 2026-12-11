# Arsip Prototipe Lama Place 2 (Main Game)

Diambil dari Studio Place 2 (`119005176932345`) pada 2026-12-11 sebelum dihapus dari place.
**Hanya referensi** — folder ini TIDAK di-sync Rojo dan TIDAK di-lint. Jangan di-`require`.
Saat sistem terkait dibangun, tulis ulang ke `code/src/game/` mengikuti aturan proyek
(Config terpusat, Net, server authority, CollectionService, tanpa Script di Workspace).

| File | Isi | Berguna untuk |
| :--- | :--- | :--- |
| `BoatControl.server.luau` | VehicleSeat + LinearVelocity/AngularVelocity, belok dinamis (makin cepat makin lambat belok), percepatan belok bertahap, berhenti paksa jika tidak di air | Pergerakan Kapal (Helm, Dynamic Turn, Grounding) |
| `WaterDetection.server.luau` | Raycast ke bawah dari kapal, cek Terrain material Water | Grounding kapal |
| `RayPos.client.luau` | Menjaga karakter menempel di lantai yang bergerak (dek kapal) via delta CFrame per frame | Berdiri/berjalan di kapal yang berlayar |
| `InventoryService.luau` + `itemconfig.luau` | Bag per pemain, stack cap per item (Wood 10, Food 5, Cannonball 6, FlintlockAmmo 15), bonus kapasitas per class (dulu disebut role), fungsi TransferItem universal | Inventory Bag & Barrel |
| `ContainerService.luau` | Barrel bertag `LootBarrel` + ProximityPrompt "Take All" (hormati sisa kapasitas Bag) | Resource Container |
| `Cannon_and_misc.luau` (bagian Cannon) | ProximityPrompt naik meriam, kunci gerak pemain, kirim ke klien | Meriam (kerangka sangat awal) |
| `Cannon_and_misc.luau` (ServerInit, InventoryController, catatan gui) | Bootstrap & print debug inventory, catatan UDim2 | Tidak dipakai |
| `Cannon_and_misc.luau` (bagian WaterBlock) | `Terrain:FillBlock(..., Water)` dari Part lalu hapus Part | Membuat laut terrain (greybox map) |

Yang dihapus dari Place 2: semua Script/LocalScript/ModuleScript prototipe di atas, `ReplicatedStorage.Events`, `ReplicatedStorage.itemconfig`, ScreenGui `CannonGUI`, `BarrelInventoryGUI`, `BackpackGUI`. Objek 3D (Island, Boat, Barrel, Model, PlanePart, WaterBlock) dibiarkan.
