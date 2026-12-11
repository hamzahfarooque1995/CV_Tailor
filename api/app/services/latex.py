"""LaTeX helpers (spec 7.4).

Every piece of user text is escaped before it goes into a LaTeX template, so a
"%" or "&" in a CV bullet can never break the PDF or inject LaTeX commands.
"""

_REPLACEMENTS = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


def escape_latex(text: str) -> str:
    return "".join(_REPLACEMENTS.get(ch, ch) for ch in text)
