local payload = "__WORDS__"
local function bench()
  local parts, start = {}, 1
  while true do
    local stop = string.find(payload, " ", start, true)
    parts[#parts+1] = string.sub(payload, start, stop and stop-1 or #payload)
    if not stop then break end
    start = stop+1
  end
  local counts, out = {}, {}
  for _, word in ipairs(parts) do
    if not counts[word] then counts[word] = 0 end
    counts[word] = counts[word]+1
  end
  for i=0,7 do out[#out+1] = tostring(counts["w"..i] or 0) end
  return table.concat(out, ",")
end
print(bench())
