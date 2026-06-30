import pytest

from fisauto.opcion import Opcion
from fisauto.parser import _extraer_grupo_llaves, _extraer_opcion, parsear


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


def test_opcion_simple_incorrecta_se_devuelve_tal_cual():
    resultado = _extraer_opcion(" El caso de uso opcional")
    assert resultado == Opcion(contenido="El caso de uso opcional", es_correcta=False)


def test_opcion_simple_correcta_se_desenvuelve():
    resultado = _extraer_opcion(r" \correcta{El caso de uso opcional}")
    assert resultado == Opcion(contenido="El caso de uso opcional", es_correcta=True)


def test_opcion_correcta_con_imagen_anidada_preserva_llaves():
    resultado = _extraer_opcion(
        r" \correcta{\includegraphics[width=0.38\textwidth]{image/Imagen6b.jpg}}"
    )
    assert resultado == Opcion(
        contenido=r"\includegraphics[width=0.38\textwidth]{image/Imagen6b.jpg}",
        es_correcta=True,
    )


def test_opcion_correcta_con_doble_anidamiento():
    resultado = _extraer_opcion(r"\correcta{\textbf{respuesta}}")
    assert resultado.es_correcta is True
    assert resultado.contenido == r"\textbf{respuesta}"


def test_opcion_correcta_vacia():
    resultado = _extraer_opcion(r"\correcta{}")
    assert resultado == Opcion(contenido="", es_correcta=True)


def test_opcion_correcta_sin_cierre_lanza_error():
    with pytest.raises(ValueError, match="desbalanceadas"):
        _extraer_opcion(r"\correcta{texto sin cerrar")


def test_opcion_con_caracteres_utf8():
    resultado = _extraer_opcion(r"\correcta{¿Qué año? Ñoño café 中文}")
    assert resultado.contenido == "¿Qué año? Ñoño café 中文"
    assert resultado.es_correcta is True


def test_extraer_grupo_llaves_simple_sin_anidacion():
    contenido, pos = _extraer_grupo_llaves("{hola}", 0)
    assert contenido == "hola"
    assert pos == 6


def test_extraer_grupo_llaves_un_nivel_anidado():
    contenido, _pos = _extraer_grupo_llaves(r"{texto \cmd{interior} fin}", 0)
    assert contenido == r"texto \cmd{interior} fin"


def test_extraer_grupo_llaves_tres_niveles_anidados():
    contenido, _pos = _extraer_grupo_llaves(r"{a{b{c{d}e}f}g}", 0)
    assert contenido == r"a{b{c{d}e}f}g"


def test_extraer_grupo_llaves_no_empieza_en_llave_lanza_error():
    with pytest.raises(ValueError, match="apertura"):
        _extraer_grupo_llaves("hola", 0)


def test_extraer_grupo_llaves_sin_cierre_lanza_error():
    with pytest.raises(ValueError, match="desbalanceadas"):
        _extraer_grupo_llaves("{texto sin cerrar", 0)


def test_parsear_pregunta_con_needspace_explicito(tmp_path):
    contenido = _tex_completo(
        r"\pregunta[14] Enunciado largo"
        "\n"
        r"\begin{enumerate}[label=\alph*)]"
        "\n"
        r"\item A" "\n"
        r"\item \correcta{B}" "\n"
        r"\end{enumerate}"
    )
    ruta = tmp_path / "needspace.tex"
    ruta.write_text(contenido, encoding="utf-8")
    examen = parsear(ruta)
    assert examen.preguntas[0].needspace == 14


def test_parsear_pregunta_sin_needspace_usa_default(tmp_path):
    contenido = _tex_completo(
        r"\pregunta Enunciado normal"
        "\n"
        r"\begin{enumerate}[label=\alph*)]"
        "\n"
        r"\item A" "\n"
        r"\item \correcta{B}" "\n"
        r"\end{enumerate}"
    )
    ruta = tmp_path / "default_needspace.tex"
    ruta.write_text(contenido, encoding="utf-8")
    examen = parsear(ruta)
    assert examen.preguntas[0].needspace == 10


def test_parsear_pregunta_con_corchete_no_numerico_en_enunciado(tmp_path):
    contenido = _tex_completo(
        r"\pregunta [Considere el conjunto] ¿Cuántos elementos tiene?"
        "\n"
        r"\begin{enumerate}[label=\alph*)]"
        "\n"
        r"\item 1" "\n"
        r"\item \correcta{2}" "\n"
        r"\end{enumerate}"
    )
    ruta = tmp_path / "corchete_no_numerico.tex"
    ruta.write_text(contenido, encoding="utf-8")
    examen = parsear(ruta)
    assert examen.preguntas[0].needspace == 10
    assert "Considere el conjunto" in examen.preguntas[0].enunciado


def test_parsear_pregunta_formato_grid(tmp_path):
    contenido = _tex_completo(
        r"\pregunta Selecciona la imagen correcta:"
        "\n"
        r"\opcionesGrid{0.30\textwidth}"
        "\n"
        r"{op A}"
        "\n"
        r"{\correcta{op B}}"
        "\n"
        r"{op C}"
        "\n"
        r"{op D}"
    )
    ruta = tmp_path / "grid.tex"
    ruta.write_text(contenido, encoding="utf-8")
    examen = parsear(ruta)
    p = examen.preguntas[0]
    assert p.formato == "grid"
    assert len(p.opciones) == 4
    assert p.opciones[1].es_correcta is True


def test_parsear_pregunta_sin_marcador_de_formato_lanza_error(tmp_path):
    contenido = _tex_completo(r"\pregunta Pregunta sin opciones")
    ruta = tmp_path / "sin_marcador.tex"
    ruta.write_text(contenido, encoding="utf-8")
    with pytest.raises(ValueError, match="bloque de opciones"):
        parsear(ruta)


def test_parsear_pregunta_con_ambos_marcadores_lanza_error(tmp_path):
    contenido = _tex_completo(
        r"\pregunta Ambiguo"
        "\n"
        r"\opcionesGrid{0.3\textwidth}{a}{b}{c}{d}"
        "\n"
        r"\begin{enumerate}"
        "\n"
        r"\item X" "\n"
        r"\end{enumerate}"
    )
    ruta = tmp_path / "ambiguo.tex"
    ruta.write_text(contenido, encoding="utf-8")
    with pytest.raises(ValueError, match="a la vez"):
        parsear(ruta)


def test_parsear_examen_con_muchas_preguntas(tmp_path):
    preguntas_tex = []
    for i in range(50):
        preguntas_tex.append(
            f"\\pregunta Pregunta numero {i}\n"
            r"\begin{enumerate}[label=\alph*)]" "\n"
            r"\item X" "\n"
            r"\item \correcta{Y}" "\n"
            r"\end{enumerate}"
        )
    contenido = _tex_completo(*preguntas_tex)
    ruta = tmp_path / "muchas.tex"
    ruta.write_text(contenido, encoding="utf-8")
    examen = parsear(ruta)
    assert len(examen.preguntas) == 50


def test_parsear_pregunta_con_muchas_opciones(tmp_path):
    items = "\n".join([r"\item " + chr(65 + i) for i in range(10)])
    items_con_correcta = items.replace(r"\item C", r"\item \correcta{C}", 1)
    contenido = _tex_completo(
        r"\pregunta Pregunta con muchas opciones"
        "\n"
        r"\begin{enumerate}[label=\alph*)]"
        "\n"
        + items_con_correcta + "\n"
        r"\end{enumerate}"
    )
    ruta = tmp_path / "muchas_opciones.tex"
    ruta.write_text(contenido, encoding="utf-8")
    examen = parsear(ruta)
    assert len(examen.preguntas[0].opciones) == 10
