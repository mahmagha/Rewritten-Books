-- LaTeX only: set line blocks (verse) inside a verse environment with margins and spacing
function LineBlock(el)
  if FORMAT:match('latex') then
    return { pandoc.RawBlock('latex', '\\begin{verse}\\vspace{0.4em}'), el,
             pandoc.RawBlock('latex', '\\vspace{0.4em}\\end{verse}') }
  end
end
