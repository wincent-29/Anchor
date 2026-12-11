--!strict
-- Memuat semua ModuleScript dalam satu/lebih folder (Services/Controllers) dengan siklus Init -> Start.
-- Init: setup sinkron (tidak boleh yield), dijalankan untuk SEMUA modul dulu.
-- Start: dijalankan setelah semua modul selesai Init (boleh yield, tiap modul di thread sendiri).

export type Module = {
	Init: ((self: any) -> ())?,
	Start: ((self: any) -> ())?,
	[any]: any,
}

local Loader = {}

function Loader.loadFolders(folders: { Instance? }): { [string]: Module }
	local modules: { [string]: Module } = {}

	for _, folder in folders do
		if folder then
			for _, child in folder:GetChildren() do
				if child:IsA("ModuleScript") then
					assert(not modules[child.Name], `[Loader] Nama modul ganda: {child.Name}`)
					modules[child.Name] = require(child) :: any
				end
			end
		end
	end

	for name, module in modules do
		if module.Init then
			local ok, err = pcall(module.Init, module)
			if not ok then
				warn(`[Loader] {name}.Init gagal: {err}`)
			end
		end
	end

	for name, module in modules do
		if module.Start then
			task.spawn(function()
				local ok, err = pcall(module.Start, module)
				if not ok then
					warn(`[Loader] {name}.Start gagal: {err}`)
				end
			end)
		end
	end

	return modules
end

function Loader.loadFolder(folder: Instance?): { [string]: Module }
	return Loader.loadFolders({ folder })
end

return Loader
