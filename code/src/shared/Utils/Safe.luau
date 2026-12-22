--!strict
-- Menjalankan satu langkah dari loop panjang tanpa mematikan loopnya saat ada error.
--   Safe.call("Hull", tick, dt)  -> true bila berhasil
-- Panggil per benda (per musuh, per kapal), supaya satu yang rusak tidak menghentikan yang lain. Error dengan label
-- yang sama hanya ditulis sekali per REPORT_INTERVAL, jadi Output tidak kebanjiran.

local REPORT_INTERVAL = 10 -- detik

local Safe = {}

local reportedAt: { [string]: number } = {}

local function trace(err: unknown): string
	return debug.traceback(tostring(err), 2)
end

function Safe.call(label: string, step: (...any) -> ...any, ...: any): boolean
	local ok, err = xpcall(step, trace, ...)
	if not ok then
		local now = os.clock()
		local last = reportedAt[label]
		if not last or now - last >= REPORT_INTERVAL then
			reportedAt[label] = now
			warn(`[{label}] Langkah dilewati karena error: {err}`)
		end
	end
	return ok
end

return Safe
