--!strict
-- Hitungan Gold yang harus sama di server (transaksi) & klien (tampilan).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local MerchantConfig = Config.Merchant

local TradeMath = {}

-- Bagian tiap pemain dari nilai satu peti. Dibulatkan ke atas supaya tidak ada Gold yang hilang.
function TradeMath.share(gold: number, playerCount: number): number
	return math.ceil(gold / math.max(playerCount, 1))
end

-- Harga satu barang di merchant jenis `merchantId`.
function TradeMath.price(merchantId: string, goodId: string): number
	return math.ceil(MerchantConfig.Goods[goodId].Price * MerchantConfig.Merchants[merchantId].PriceMultiplier)
end

return TradeMath
