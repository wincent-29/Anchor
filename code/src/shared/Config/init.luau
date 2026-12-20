--!strict
-- Titik masuk tunggal semua Config. Seluruh tabel dibekukan rekursif (read-only).
-- Klien boleh membaca untuk tampilan UI, tapi server tetap satu-satunya sumber validasi.

local Freeze = require(script.Parent.Utils.Freeze)

return Freeze.deep({
	AggressiveWave = require(script.AggressiveWaveConfig),
	AICrew = require(script.AICrewConfig),
	Balancing = require(script.BalancingConfig),
	Beacon = require(script.BeaconConfig),
	Camera = require(script.CameraConfig),
	Classes = require(script.ClassesConfig),
	Combat = require(script.CombatConfig),
	Crew = require(script.CrewConfig),
	CrewScaling = require(script.CrewScalingConfig),
	Data = require(script.DataConfig),
	Dev = require(script.DevConfig),
	Economy = require(script.EconomyAndBuffsConfig),
	Enemies = require(script.EnemiesConfig),
	FortBuilds = require(script.FortBuildsConfig),
	FortGates = require(script.FortGatesConfig),
	Fortress = require(script.FortressConfig),
	FortressLayout = require(script.FortressLayoutConfig),
	GameHud = require(script.GameHudConfig),
	Gold = require(script.GoldConfig),
	Hull = require(script.HullConfig),
	IslandContent = require(script.IslandContentConfig),
	IslandLayouts = require(script.IslandLayoutsConfig),
	Life = require(script.LifeConfig),
	Lobby = require(script.LobbyConfig),
	Merchant = require(script.MerchantConfig),
	Modes = require(script.ModesConfig),
	Resources = require(script.ResourcesConfig),
	Session = require(script.SessionConfig),
	Ships = require(script.ShipsConfig),
	Shop = require(script.ShopConfig),
	Sim = require(script.SimConfig),
	Tools = require(script.ToolsConfig),
	Treasure = require(script.TreasureConfig),
	Ui = require(script.UiConfig),
	Waves = require(script.WaveConfig),
	World = require(script.WorldConfig),
})
