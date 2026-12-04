local n = 10
local function bench()
  local i, total = 0, 0
  while i < n do total = total + i*i; i = i + 1 end
  return total
end
print(bench())
