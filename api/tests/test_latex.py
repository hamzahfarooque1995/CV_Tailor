from app.services.latex import escape_latex


def test_special_characters_are_escaped():
    assert escape_latex("50% faster & 2x_cheaper") == r"50\% faster \& 2x\_cheaper"


def test_backslash_and_braces():
    assert escape_latex(r"\input{x}") == r"\textbackslash{}input\{x\}"


def test_plain_text_unchanged():
    assert escape_latex("Developed C firmware") == "Developed C firmware"
