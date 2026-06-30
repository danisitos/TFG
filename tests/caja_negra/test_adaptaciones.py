import pytest

from fisauto.adaptaciones import (
    baja_vision,
    dificultad_cognitiva,
    dislexia,
    tdah,
)
from fisauto.examen import Examen
from fisauto.opcion import Opcion
from fisauto.pregunta import Pregunta


def _examen_para_adaptar() -> Examen:
    enunciado_largo = (
        "Esta es una pregunta de enunciado deliberadamente largo "
        "para que supere el umbral de longitud y dispare la "
        "reformulacion semantica del modelo de lenguaje en las "
        "adaptaciones TDAH y dificultad cognitiva. "
        "Sigue siendo coherente porque preserva su estructura."
    )
    p_corta = Pregunta(
        enunciado="¿2+2?",
        opciones=[
            Opcion("3", False),
            Opcion("4", True),
            Opcion("5", False),
        ],
    )
    p_larga = Pregunta(
        enunciado=enunciado_largo,
        opciones=[
            Opcion("A", False),
            Opcion("B", True),
            Opcion("C", False),
        ],
    )
    preambulo = r"\documentclass{article}" + "\n" + r"\begin{document}"
    cierre = "\n" + r"\end{document}"
    return Examen(preambulo=preambulo, preguntas=[p_corta, p_larga], cierre=cierre)


@pytest.fixture(autouse=True)
def desactivar_apis_llm(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


def test_baja_vision_inyecta_comandos_tipograficos():
    examen = _examen_para_adaptar()
    resultado = baja_vision.adaptar(examen)
    assert baja_vision.COMANDOS_BAJA_VISION in resultado.preambulo


def test_baja_vision_no_muta_examen_original():
    examen = _examen_para_adaptar()
    preambulo_antes = examen.preambulo
    baja_vision.adaptar(examen)
    assert examen.preambulo == preambulo_antes


def test_baja_vision_preserva_preguntas_y_opciones():
    examen = _examen_para_adaptar()
    resultado = baja_vision.adaptar(examen)
    assert resultado.preguntas == examen.preguntas


def test_baja_vision_falla_sin_begin_document():
    op = Opcion(contenido="x", es_correcta=True)
    pregunta = Pregunta(enunciado="?", opciones=[op])
    examen = Examen(preambulo="sin begin", preguntas=[pregunta], cierre="")
    with pytest.raises(ValueError, match=r"\\begin\{document\}"):
        baja_vision.adaptar(examen)


def test_dislexia_inyecta_comandos_tipograficos():
    examen = _examen_para_adaptar()
    resultado = dislexia.adaptar(examen)
    assert dislexia.COMANDOS_DISLEXIA in resultado.preambulo


def test_dislexia_no_muta_examen_original():
    examen = _examen_para_adaptar()
    preambulo_antes = examen.preambulo
    dislexia.adaptar(examen)
    assert examen.preambulo == preambulo_antes


def test_dislexia_incluye_raggedright_y_sansfamily():
    examen = _examen_para_adaptar()
    resultado = dislexia.adaptar(examen)
    assert r"\raggedright" in resultado.preambulo
    assert r"\sfdefault" in resultado.preambulo


def test_tdah_inyecta_comandos_tipograficos():
    examen = _examen_para_adaptar()
    resultado = tdah.adaptar(examen)
    assert tdah.COMANDOS_TDAH in resultado.preambulo


def test_tdah_no_muta_examen_original():
    examen = _examen_para_adaptar()
    enunciados_antes = [p.enunciado for p in examen.preguntas]
    tdah.adaptar(examen)
    assert [p.enunciado for p in examen.preguntas] == enunciados_antes


def test_tdah_reformula_solo_enunciados_largos():
    examen = _examen_para_adaptar()
    resultado = tdah.adaptar(examen)
    assert resultado.preguntas[0].enunciado == "¿2+2?"
    assert "[adaptado-simulado]" in resultado.preguntas[1].enunciado


def test_tdah_no_altera_opciones():
    examen = _examen_para_adaptar()
    resultado = tdah.adaptar(examen)
    for p_orig, p_adapt in zip(examen.preguntas, resultado.preguntas):
        assert p_orig.opciones == p_adapt.opciones


def test_dificultad_cognitiva_inyecta_comandos_tipograficos():
    examen = _examen_para_adaptar()
    resultado = dificultad_cognitiva.adaptar(examen)
    assert dificultad_cognitiva.COMANDOS_DIF_COGNITIVA in resultado.preambulo


def test_dificultad_cognitiva_no_muta_examen_original():
    examen = _examen_para_adaptar()
    enunciados_antes = [p.enunciado for p in examen.preguntas]
    dificultad_cognitiva.adaptar(examen)
    assert [p.enunciado for p in examen.preguntas] == enunciados_antes


def test_dificultad_cognitiva_reformula_enunciados_largos():
    examen = _examen_para_adaptar()
    resultado = dificultad_cognitiva.adaptar(examen)
    assert "[adaptado-simulado]" in resultado.preguntas[1].enunciado


def test_dificultad_cognitiva_no_altera_opciones():
    examen = _examen_para_adaptar()
    resultado = dificultad_cognitiva.adaptar(examen)
    for p_orig, p_adapt in zip(examen.preguntas, resultado.preguntas):
        assert p_orig.opciones == p_adapt.opciones


def test_cada_adaptacion_inyecta_comandos_distintos():
    examen = _examen_para_adaptar()
    bv = baja_vision.adaptar(examen).preambulo
    dis = dislexia.adaptar(examen).preambulo
    td = tdah.adaptar(examen).preambulo
    dc = dificultad_cognitiva.adaptar(examen).preambulo
    assert len({bv, dis, td, dc}) == 4
