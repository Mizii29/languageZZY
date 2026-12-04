local n = 10
local function term(i)
  if i % 2 == 0 then return i + 1 end
  return i - 1
end
local function bench()
  local i, total = 0, 0
  while i < n do total = total + term(i); i = i + 1 end
  return total
end
print(bench())
