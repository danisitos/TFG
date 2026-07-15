import pytest

from fisauto.examen import Examen
from fisauto.modo import COMANDO_ALUMNO, COMANDO_PROFESOR, aplicar_modo
from fisauto.opcion import Opcion
from fisauto.pregunta import Pregunta


def _examen_minimo() -> Examen:
    op = Opcion(contenido="respuesta", es_correcta=True)
    pregunta = Pregunta(enunciado="?", opciones=[op])
    preambulo = r"\documentclass{article}" + "\n" + r"\begin{document}"
    cierre = "\n" + r"\end{document}"
    return Examen(preambulo=preambulo, preguntas=[pregunta], cierre=cierre)


def test_modo_profesor_inyecta_renewcommand_en_negrita():
    examen = _examen_minimo()
    resultado = aplicar_modo(examen, "profesor")
    assert COMANDO_PROFESOR in resultado.preambulo
    idx_begin = resultado.preambulo.find(r"\begin{document}")
    idx_cmd = resultado.preambulo.find(COMANDO_PROFESOR)
    assert idx_cmd < idx_begin


def test_modo_alumno_inyecta_renewcommand_identidad():
    examen = _examen_minimo()
    resultado = aplicar_modo(examen, "alumno")
    assert COMANDO_ALUMNO in resultado.preambulo


def test_modo_no_muta_examen_original():
    examen = _examen_minimo()
    preambulo_antes = examen.preambulo
    aplicar_modo(examen, "profesor")
    assert examen.preambulo == preambulo_antes


def test_modo_devuelve_examen_nuevo():
    examen = _examen_minimo()
    resultado = aplicar_modo(examen, "alumno")
    assert resultado is not examen


def test_modo_preserva_preguntas_y_cierre():
    examen = _examen_minimo()
    resultado = aplicar_modo(examen, "profesor")
    assert resultado.preguntas == examen.preguntas
    assert resultado.cierre == examen.cierre


def test_modo_invalido_lanza_value_error():
    examen = _examen_minimo()
    with pytest.raises(ValueError, match="Modo desconocido"):
        aplicar_modo(examen, "extranjero")


def test_modo_invalido_vacio_lanza_value_error():
    examen = _examen_minimo()
    with pytest.raises(ValueError, match="Modo desconocido"):
        aplicar_modo(examen, "")


def test_modo_invalido_mayusculas_lanza_value_error():
    examen = _examen_minimo()
    with pytest.raises(ValueError, match="Modo desconocido"):
        aplicar_modo(examen, "PROFESOR")


def test_modo_sin_begin_document_en_preambulo_lanza_error():
    op = Opcion(contenido="x", es_correcta=True)
    pregunta = Pregunta(enunciado="?", opciones=[op])
    examen = Examen(preambulo="texto sin begin", preguntas=[pregunta], cierre="")
    with pytest.raises(ValueError, match=r"\\begin\{document\}"):
        aplicar_modo(examen, "profesor")


def test_modo_profesor_incluye_renewcommand_correctaimg():
    examen = _examen_minimo()
    resultado = aplicar_modo(examen, "profesor")
    assert r"\renewcommand{\correctaImg}" in resultado.preambulo
    assert r"\fbox" in resultado.preambulo


def test_modo_alumno_correctaimg_es_identidad():
    examen = _examen_minimo()
    resultado = aplicar_modo(examen, "alumno")
    assert r"\renewcommand{\correctaImg}[1]{#1}" in resultado.preambulo
