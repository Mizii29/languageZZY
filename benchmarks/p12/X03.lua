local n = 10
local function bench()
  local values, i, total = {}, 0, 0
  while i < n do values[#values + 1] = i; i = i + 1 end
  for _, value in ipairs(values) do total = total + value end
  return ("[%d, %d]"):format(#values, total)
end
print(bench())
