--!strict
-- Validator argumen dari klien (Zero Client Trust). Dipakai server sebelum memproses Remote apa pun.

local Guard = {}

-- Angka valid: bertipe number, bukan NaN, bukan +/-inf.
function Guard.isFiniteNumber(value: unknown): boolean
	return type(value) == "number" and value == value and value ~= math.huge and value ~= -math.huge
end

-- Vector3 tanpa NaN / inf (NaN dan inf membuat Magnitude ikut tidak valid).
function Guard.isFiniteVector3(value: unknown): boolean
	return typeof(value) == "Vector3" and Guard.isFiniteNumber((value :: Vector3).Magnitude)
end

-- Integer dalam rentang [min, max] (inklusif).
function Guard.isIntegerInRange(value: unknown, min: number, max: number): boolean
	if not Guard.isFiniteNumber(value) then
		return false
	end
	local n = value :: number
	return n == math.floor(n) and n >= min and n <= max
end

-- Number finite dalam rentang [min, max] (inklusif).
function Guard.isNumberInRange(value: unknown, min: number, max: number): boolean
	if not Guard.isFiniteNumber(value) then
		return false
	end
	local n = value :: number
	return n >= min and n <= max
end

-- String dengan panjang UTF-8 valid dalam batas.
function Guard.isStringWithin(value: unknown, minLength: number, maxLength: number): boolean
	if type(value) ~= "string" then
		return false
	end
	local length = utf8.len(value)
	return length ~= nil and length >= minLength and length <= maxLength
end

-- Nilai termasuk salah satu anggota daftar (misal enum string).
function Guard.isOneOf(value: unknown, options: { any }): boolean
	return table.find(options, value) ~= nil
end

-- Jarak antara dua posisi tidak melebihi batas (anti teleport-interact).
function Guard.isWithinDistance(a: Vector3, b: Vector3, maxDistance: number): boolean
	return (a - b).Magnitude <= maxDistance
end

return Guard
