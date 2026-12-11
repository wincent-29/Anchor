--!strict
-- Titik masuk tunggal semua Config. Seluruh tabel dibekukan rekursif (read-only).
-- Klien boleh membaca untuk tampilan UI, tapi server tetap satu-satunya sumber validasi.

local Freeze = require(script.Parent.Utils.Freeze)

return Freeze.deep({
	Balancing = require(script.BalancingConfig),
	Classes = require(script.ClassesConfig),
	Crew = require(script.CrewConfig),
	Data = require(script.DataConfig),
	Economy = require(script.EconomyAndBuffsConfig),
	Lobby = require(script.LobbyConfig),
	Modes = require(script.ModesConfig),
	Session = require(script.SessionConfig),
	Ships = require(script.ShipsConfig),
	Ui = require(script.UiConfig),
	Waves = require(script.WaveConfig),
	World = require(script.WorldConfig),
})
