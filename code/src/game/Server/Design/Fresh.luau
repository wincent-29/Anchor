-- Memuat DesignTools tanpa cache `require` Studio, supaya kode & Plan yang baru disinkronkan Rojo langsung terpakai.
-- Pakai: local Tools = require(game.ServerScriptService.GameServer.Design.Fresh)()

return function()
	local loaded = {}
	local function fresh(module)
		if loaded[module] == nil then
			local chunk = assert(loadstring(module.Source, module:GetFullName()))
			local environment = setmetatable({ script = module, require = fresh }, { __index = getfenv() })
			loaded[module] = setfenv(chunk, environment)()
		end
		return loaded[module]
	end
	return fresh(script.Parent)
end
