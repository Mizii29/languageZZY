local function bench()
  local file = assert(io.open("records.txt", "rb"))
  local content = assert(file:read("a"))
  assert(file:close())
  local rows, total, start = 0, 0, 1
  while start <= #content do
    local stop = assert(content:find("\n", start, true))
    local line = content:sub(start, stop-1)
    local comma = assert(line:find(",", 1, true))
    total = total + assert(tonumber(line:sub(1, comma-1)))
    rows = rows+1
    start = stop+1
  end
  print(("%d,%d"):format(rows, total))
end
bench()
