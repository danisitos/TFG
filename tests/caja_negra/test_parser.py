from pathlib import Path

import pytest

from fisauto.parser import parsear


PREAMBULO_MIN = (
    r"\documentclass{article}"
    "\n"
    r"\newcommand{\correcta}[1]{\textbf{#1}}"
    "\n"
    r"\newcommand{\pregunta}[1][10]{\item}"
    "\n"
    r"\begin{document}"
    "\n"
    r"\begin{enumerate}"
    "\n"
)

CIERRE_MIN = (
    "\n"
    r"\end{enumerate}"
    "\n"
    r"\end{document}"
    "\n"
)


def _tex_completo(*preguntas_tex: str) -> str:
    return PREAMBULO_MIN + "\n".join(preguntas_tex) + CIERRE_MIN


def test_parsear_tex_vacio_lanza_error(tmp_path: Path):
    ruta = tmp_path / "vacio.tex"
    ruta.write_text("", encoding="utf-8")
    with pytest.raises(ValueError, match=r"\\begin\{document\}"):
        parsear(ruta)


def test_parsear_solo_preambulo_sin_begin_document(tmp_path: Path):
    ruta = tmp_path / "solo_preambulo.tex"
    ruta.write_text(r"\documentclass{article}", encoding="utf-8")
    with pytest.raises(ValueError, match=r"\\begin\{document\}"):
        parsear(ruta)


def test_parsear_solo_preguntas_sin_begin_document(tmp_path: Path):
    ruta = tmp_path / "solo_preguntas.tex"
    ruta.write_text(r"\pregunta Una pregunta", encoding="utf-8")
    with pytest.raises(ValueError, match=r"\\begin\{document\}"):
        parsear(ruta)


def test_parsear_solo_end_document_sin_begin(tmp_path: Path):
    ruta = tmp_path / "solo_end.tex"
    ruta.write_text(r"\end{document}", encoding="utf-8")
    with pytest.raises(ValueError, match=r"\\begin\{document\}"):
        parsear(ruta)


def test_parsear_preguntas_mas_cierre_sin_preambulo(tmp_path: Path):
    ruta = tmp_path / "preguntas_cierre.tex"
    ruta.write_text(r"\pregunta P1" + "\n" + r"\end{document}", encoding="utf-8")
    with pytest.raises(ValueError, match=r"\\begin\{document\}"):
        parsear(ruta)


def test_parsear_preguntas_mas_preambulo_sin_end_document(tmp_path: Path):
    ruta = tmp_path / "sin_end.tex"
    contenido = (
        r"\documentclass{article}" "\n"
        r"\begin{document}" "\n"
        r"\pregunta P1"
    )
    ruta.write_text(contenido, encoding="utf-8")
    with pytest.raises(ValueError, match=r"\\end\{document\}"):
        parsear(ruta)


def test_parsear_documento_valido_sin_preguntas(tmp_path: Path):
    ruta = tmp_path / "sin_preguntas.tex"
    contenido = (
        r"\documentclass{article}" "\n"
        r"\begin{document}" "\n"
        "Texto sin preguntas." "\n"
        r"\end{document}"
    )
    ruta.write_text(contenido, encoding="utf-8")
    with pytest.raises(ValueError, match="preguntas"):
        parsear(ruta)


def test_parsear_examen_con_una_pregunta_lista(tmp_path: Path):
    contenido = _tex_completo(
        r"\pregunta ¿Cuanto es 2+2?"
        "\n"
        r"\begin{enumerate}[label=\alph*)]"
        "\n"
        r"\item 3" "\n"
        r"\item \correcta{4}" "\n"
        r"\item 5" "\n"
        r"\end{enumerate}"
    )
    ruta = tmp_path / "una_pregunta.tex"
    ruta.write_text(contenido, encoding="utf-8")
    examen = parsear(ruta)
    assert len(examen.preguntas) == 1
    p = examen.preguntas[0]
    assert "2+2" in p.enunciado
    assert len(p.opciones) == 3
    correctas = [o for o in p.opciones if o.es_correcta]
    assert len(correctas) == 1
    assert correctas[0].contenido == "4"


def test_parsear_pregunta_con_utf8_en_enunciado(tmp_path: Path):
    contenido = _tex_completo(
        r"\pregunta ¿Cuál es la capital de España? Año 2026."
        "\n"
        r"\begin{enumerate}[label=\alph*)]"
        "\n"
        r"\item Barcelona" "\n"
        r"\item \correcta{Madrid}" "\n"
        r"\item París" "\n"
        r"\end{enumerate}"
    )
    ruta = tmp_path / "utf8.tex"
    ruta.write_text(contenido, encoding="utf-8")
    examen = parsear(ruta)
    assert "¿Cuál" in examen.preguntas[0].enunciado
    assert "España" in examen.preguntas[0].enunciado


def test_parsear_pregunta_con_salto_de_linea_latex_en_enunciado(tmp_path: Path):
    contenido = _tex_completo(
        r"\pregunta Linea 1 \\ Linea 2"
        "\n"
        r"\begin{enumerate}[label=\alph*)]"
        "\n"
        r"\item A" "\n"
        r"\item \correcta{B}" "\n"
        r"\end{enumerate}"
    )
    ruta = tmp_path / "salto_linea.tex"
    ruta.write_text(contenido, encoding="utf-8")
    examen = parsear(ruta)
    assert r"\\" in examen.preguntas[0].enunciado


def test_parsear_examen_real_main_tex():
    ruta = Path("examples/main.tex")
    if not ruta.exists():
        pytest.skip("examples/main.tex no disponible en este entorno")
    examen = parsear(ruta)
    assert len(examen.preguntas) == 15
    for i, p in enumerate(examen.preguntas, start=1):
        correctas = sum(1 for o in p.opciones if o.es_correcta)
        assert correctas == 1, f"Pregunta {i} tiene {correctas} correctas"
    formatos = {p.formato for p in examen.preguntas}
    assert "lista" in formatos
    assert "grid" in formatos


def test_parsear_examen_ejemplo_matematicas():
    ruta = Path("examples/main_matematicas.tex")
    if not ruta.exists():
        pytest.skip("examples/main_matematicas.tex no disponible")
    examen = parsear(ruta)
    assert len(examen.preguntas) == 15


def test_parsear_pregunta_sin_enunciado_lanza_error(tmp_path: Path):
    contenido = _tex_completo(
        r"\pregunta"
        "\n"
        r"\begin{enumerate}[label=\alph*)]"
        "\n"
        r"\item Londres" "\n"
        r"\item \correcta{Madrid}" "\n"
        r"\end{enumerate}"
    )
    ruta = tmp_path / "sin_enunciado.tex"
    ruta.write_text(contenido, encoding="utf-8")
    with pytest.raises(ValueError, match="no tiene enunciado"):
        parsear(ruta)


def test_parsear_pregunta_sin_opcion_correcta_lanza_error(tmp_path: Path):
    contenido = _tex_completo(
        r"\pregunta ¿Cual es la capital de Francia?"
        "\n"
        r"\begin{enumerate}[label=\alph*)]"
        "\n"
        r"\item Londres" "\n"
        r"\item Madrid" "\n"
        r"\end{enumerate}"
    )
    ruta = tmp_path / "sin_correcta.tex"
    ruta.write_text(contenido, encoding="utf-8")
    with pytest.raises(ValueError, match="no tiene ninguna opción correcta"):
        parsear(ruta)


def test_parsear_pregunta_con_varias_correctas_lanza_error(tmp_path: Path):
    contenido = _tex_completo(
        r"\pregunta ¿Cual es la capital de Francia?"
        "\n"
        r"\begin{enumerate}[label=\alph*)]"
        "\n"
        r"\item \correcta{Paris}" "\n"
        r"\item \correcta{Madrid}" "\n"
        r"\end{enumerate}"
    )
    ruta = tmp_path / "varias_correctas.tex"
    ruta.write_text(contenido, encoding="utf-8")
    with pytest.raises(ValueError, match="opciones correctas"):
        parsear(ruta)
