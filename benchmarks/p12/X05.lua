local n = 10
local function bench()
  local source, current, target, width = {}, {}, {}, 1
  for i=1,n do source[i] = {(i-1)*17%13, i-1}; current[i] = source[i] end
  while width < n do
    local start = 1
    while start <= n do
      local mid, stop = math.min(start+width,n+1), math.min(start+2*width,n+1)
      local a, b = start, mid
      for pos=start,stop-1 do
        if b == stop or (a < mid and current[a][1] <= current[b][1]) then
          target[pos] = current[a]; a = a + 1
        else
          target[pos] = current[b]; b = b + 1
        end
      end
      start = stop
    end
    current, target = target, current
    width = width*2
  end
  local ids = {}
  for i=1,n do
    if source[i][2] ~= i-1 then return "source mutated" end
    ids[i] = tostring(current[i][2])
  end
  return table.concat(ids, ",")
end
print(bench())
