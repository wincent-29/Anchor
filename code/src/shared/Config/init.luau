--!strict
-- Titik masuk tunggal semua Config. Seluruh tabel dibekukan rekursif (read-only).
-- Semua angka yang membuat game lebih susah / gampang ada di folder Balancing; berkas <Domain>Config mengambilnya dari sana,
-- jadi kode game tetap membaca Config.<Domain>.
-- Klien boleh membaca untuk tampilan UI, tapi server tetap satu-satunya sumber validasi.

local LivePlans = require(script.Parent.Design.LivePlans)
local Freeze = require(script.Parent.Utils.Freeze)

LivePlans.apply(script.Plans) -- wajib sebelum Config lain dibaca

return Freeze.deep({
	AggressiveWave = require(script.AggressiveWaveConfig),
	AICrew = require(script.AICrewConfig),
	Aim = require(script.AimConfig),
	Archetypes = require(script.ArchetypesConfig),
	Beacon = require(script.BeaconConfig),
	Camera = require(script.CameraConfig),
	Classes = require(script.ClassesConfig),
	Combat = require(script.CombatConfig),
	Crew = require(script.CrewConfig),
	CrewScaling = require(script.Balancing.Modes).CrewScaling,
	Data = require(script.DataConfig),
	Dev = require(script.DevConfig),
	Economy = require(script.EconomyAndBuffsConfig),
	Enemies = require(script.EnemiesConfig),
	EnemyAnimations = require(script.EnemyAnimationsConfig),
	EnemyShots = require(script.EnemyShotsConfig),
	Floodgates = require(script.FloodgatesConfig),
	FortBuilds = require(script.FortBuildsConfig),
	FortGates = require(script.FortGatesConfig),
	FortGuards = require(script.FortGuardsConfig),
	Fortress = require(script.FortressConfig),
	FortressLayout = require(script.FortressLayoutConfig),
	GameHud = require(script.GameHudConfig),
	Gold = require(script.GoldConfig),
	HitFeedback = require(script.HitFeedbackConfig),
	Hull = require(script.HullConfig),
	Interaction = require(script.InteractionConfig),
	IslandCharts = require(script.IslandChartsConfig),
	IslandContent = require(script.IslandContentConfig),
	IslandLayouts = require(script.IslandLayoutsConfig),
	IslandPlans = require(script.IslandPlansConfig),
	IslandQuests = require(script.IslandQuests),
	Life = require(script.LifeConfig),
	Lobby = require(script.LobbyConfig),
	Merchant = require(script.MerchantConfig),
	Modes = require(script.ModesConfig),
	Movement = require(script.MovementConfig),
	Moves = require(script.Moves),
	Resources = require(script.ResourcesConfig),
	Session = require(script.SessionConfig),
	ShipOrders = require(script.ShipOrdersConfig),
	Ships = require(script.ShipsConfig),
	Shop = require(script.ShopConfig),
	Squad = require(script.SquadConfig),
	Tools = require(script.ToolsConfig),
	ToolSkills = require(script.ToolSkillsConfig),
	Treasure = require(script.TreasureConfig),
	Ui = require(script.UiConfig),
	Vfx = require(script.VfxConfig),
	Waves = require(script.WaveConfig),
	World = require(script.WorldConfig),
})
