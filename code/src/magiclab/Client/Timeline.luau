--!strict
-- Garis waktu satu jurus: `at` = kejadian sekali, `during` = dipanggil tiap frame selama rentang (alpha 0..1).
-- Semua efek & gerakan jurus memakai detik yang sama dengan `Beat`, jadi serempak dengan animasi dan suaranya.

local RunService = game:GetService("RunService")

local Timeline = {}
Timeline.__index = Timeline

type Event = { time: number, run: () -> () }
type Span = { from: number, to: number, run: (number, number, number) -> (), closed: boolean }
export type Timeline = typeof(setmetatable(
	{} :: { _events: { Event }, _spans: { Span }, _finish: { () -> () }, _connection: RBXScriptConnection? },
	Timeline
))

function Timeline.new(): Timeline
	return setmetatable({ _events = {}, _spans = {}, _finish = {}, _connection = nil }, Timeline) :: any
end

function Timeline.at(self: Timeline, time: number, run: () -> ())
	table.insert(self._events, { time = time, run = run })
end

-- run(alpha, elapsed, deltaTime); frame terakhir dijamin alpha = 1.
function Timeline.during(self: Timeline, from: number, to: number, run: (number, number, number) -> ())
	table.insert(self._spans, { from = from, to = to, run = run, closed = false })
end

-- Ulangi `run` tiap `every` detik selama rentang.
function Timeline.every(self: Timeline, from: number, to: number, every: number, run: (number) -> ())
	local count = math.floor((to - from) / every)
	for index = 0, count do
		self:at(from + index * every, function()
			run(index / math.max(count, 1))
		end)
	end
end

function Timeline.onFinish(self: Timeline, run: () -> ())
	table.insert(self._finish, run)
end

function Timeline.play(self: Timeline, length: number)
	table.sort(self._events, function(a, b)
		return a.time < b.time
	end)
	local start = os.clock()
	local nextEvent = 1
	self._connection = RunService.RenderStepped:Connect(function(dt)
		local now = os.clock() - start
		while self._events[nextEvent] and self._events[nextEvent].time <= now do
			local event = self._events[nextEvent]
			nextEvent += 1
			task.spawn(event.run) -- satu efek yang error tidak boleh menghentikan jurusnya
		end
		for _, span in self._spans do
			if not span.closed and now >= span.from then
				local alpha = math.min((now - span.from) / (span.to - span.from), 1)
				span.closed = alpha >= 1
				task.spawn(span.run, alpha, now, dt)
			end
		end
		if now >= length then
			(self._connection :: RBXScriptConnection):Disconnect()
			for _, run in self._finish do
				task.spawn(run)
			end
		end
	end)
end

return Timeline
