--!strict
-- Memuat semua ModuleScript dalam satu/lebih folder (Services/Controllers) dengan siklus Init -> Start.
-- Init: setup sinkron (tidak boleh yield), dijalankan untuk SEMUA modul dulu.
-- Start: dijalankan setelah semua modul selesai Init (boleh yield, tiap modul di thread sendiri).
-- Modul yang gagal dilaporkan lewat `onFailure`; modul lain tetap jalan. Server: pakai ServerShared/ServerBoot.

export type Module = {
	Init: ((self: any) -> ())?,
	Start: ((self: any) -> ())?,
	Critical: boolean?, -- true = server tidak layak dipakai bila modul ini gagal
	[any]: any,
}
-- `module` nil = gagal saat di-require.
export type OnFailure = (name: string, module: Module?) -> ()

local Loader = {}

local function trace(err: unknown): string
	return debug.traceback(tostring(err), 2)
end

function Loader.loadFolders(folders: { Instance? }, onFailure: OnFailure?): { [string]: Module }
	local modules: { [string]: Module } = {}

	local function run(name: string, stage: string, module: Module?, callback: (...any) -> ...any, argument: any): any
		local ok, result = xpcall(callback, trace, argument)
		if ok then
			return result
		end
		warn(`[Loader] {name}.{stage} gagal: {result}`)
		if onFailure then
			onFailure(name, module)
		end
		return nil
	end

	for _, folder in folders do
		if folder then
			for _, child in folder:GetChildren() do
				if child:IsA("ModuleScript") then
					assert(not modules[child.Name], `[Loader] Nama modul ganda: {child.Name}`)
					modules[child.Name] = run(child.Name, "require", nil, require :: any, child)
				end
			end
		end
	end

	for name, module in modules do
		if module.Init then
			run(name, "Init", module, module.Init, module)
		end
	end

	for name, module in modules do
		if module.Start then
			task.spawn(run, name, "Start", module, module.Start, module)
		end
	end

	return modules
end

function Loader.loadFolder(folder: Instance?): { [string]: Module }
	return Loader.loadFolders({ folder })
end

return Loader
