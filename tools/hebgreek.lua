-- XeLaTeX books: wrap Hebrew and Greek runs in font-switching macros. Text is not changed;
-- only the invisible U+200E / U+200F direction marks are dropped from the typeset output
-- (the \hebrew wrapper sets the direction itself). They stay in the Markdown source.
local function script(cp)
  if cp >= 0x590 and cp <= 0x5FF then return 'hebrew' end
  if (cp >= 0x370 and cp <= 0x3FF) or (cp >= 0x1F00 and cp <= 0x1FFF) then return 'greek' end
  return nil
end
function Str(el)
  if not el.text:find('[\xCD-\xD7\xE1\xE2][\x80-\xBF]') then return nil end
  local out, cur, buf = {}, nil, {}
  local function flush()
    if #buf > 0 then
      local s = table.concat(buf)
      if cur then s = '\\' .. cur .. '{' .. s .. '}' end
      out[#out + 1] = s; buf = {}
    end
  end
  local found = false
  for _, cp in utf8.codes(el.text) do
    if cp == 0x200E or cp == 0x200F then
      -- dropped
    else
      local sc = script(cp)
      if sc then found = true end
      if sc ~= cur then flush(); cur = sc end
      buf[#buf + 1] = utf8.char(cp)
    end
  end
  flush()
  if not found then return nil end
  return pandoc.RawInline('latex', table.concat(out))
end
