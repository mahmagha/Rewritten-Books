-- LaTeX only: line blocks become a verse environment; block quotes keep pandoc's quote environment.
function LineBlock(el)
  if FORMAT:match('latex') then
    return { pandoc.RawBlock('latex', '\\begin{verse}\\vspace{0.4em}'), el,
             pandoc.RawBlock('latex', '\\vspace{0.4em}\\end{verse}') }
  end
end

function HorizontalRule()
  if FORMAT:match('latex') then return pandoc.RawBlock('latex', '\\scenebreak') end
end
