import pytest

from fisauto.adaptaciones import baja_vision, dislexia
from fisauto.barajar import barajar
from fisauto.examen import Examen
from fisauto.modo import aplicar_modo
from fisauto.opcion import Opcion
from fisauto.pregunta import Pregunta


@pytest.fixture(autouse=True)
def desactivar_apis_llm(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


def _examen_con_preambulo_valido() -> Examen:
    preguntas = [
        Pregunta(
            enunciado="¿2+2?",
            opciones=[
                Opcion("1", False),
                Opcion("2", False),
                Opcion("3", False),
                Opcion("4", True),
            ],
        ),
        Pregunta(
            enunciado="¿Capital de Francia?",
            opciones=[
                Opcion("Berlín", False),
                Opcion("París", True),
                Opcion("Roma", False),
                Opcion("Madrid", False),
            ],
        ),
        Pregunta(
            enunciado="¿Año de la Revolución Francesa?",
            opciones=[
                Opcion("1492", False),
                Opcion("1789", True),
                Opcion("1804", False),
                Opcion("1815", False),
            ],
        ),
    ]
    preambulo = r"\documentclass{article}" + "\n" + r"\begin{document}"
    cierre = "\n" + r"\end{document}"
    return Examen(preambulo=preambulo, preguntas=preguntas, cierre=cierre)


def test_misma_semilla_sin_adaptacion_byte_a_byte_identico():
    examen = _examen_con_preambulo_valido()
    a = barajar(examen, seed=42)
    b = barajar(examen, seed=42)
    assert a.to_latex() == b.to_latex()


def test_misma_semilla_adaptacion_tipografica_preserva_orden_de_preguntas():
    examen = _examen_con_preambulo_valido()
    base = barajar(examen, seed=42)
    con_bv = baja_vision.adaptar(base)
    con_dis = dislexia.adaptar(base)
    enunciados_base = [p.enunciado for p in base.preguntas]
    enunciados_bv = [p.enunciado for p in con_bv.preguntas]
    enunciados_dis = [p.enunciado for p in con_dis.preguntas]
    assert enunciados_base == enunciados_bv
    assert enunciados_base == enunciados_dis


def test_misma_semilla_adaptacion_tipografica_preserva_orden_de_opciones():
    examen = _examen_con_preambulo_valido()
    base = barajar(examen, seed=42)
    con_bv = baja_vision.adaptar(base)
    con_dis = dislexia.adaptar(base)
    for p_base, p_bv, p_dis in zip(
        base.preguntas, con_bv.preguntas, con_dis.preguntas
    ):
        assert p_base.opciones == p_bv.opciones
        assert p_base.opciones == p_dis.opciones


def test_misma_semilla_adaptaciones_distintas_producen_preambulos_distintos():
    examen = _examen_con_preambulo_valido()
    base = barajar(examen, seed=42)
    con_bv = baja_vision.adaptar(base)
    con_dis = dislexia.adaptar(base)
    assert base.preambulo != con_bv.preambulo
    assert base.preambulo != con_dis.preambulo
    assert con_bv.preambulo != con_dis.preambulo


def test_misma_semilla_modos_profesor_y_alumno_preservan_orden():
    examen = _examen_con_preambulo_valido()
    base = barajar(examen, seed=42)
    modo_profesor = aplicar_modo(base, "profesor")
    modo_alumno = aplicar_modo(base, "alumno")
    enunciados_profesor = [p.enunciado for p in modo_profesor.preguntas]
    enunciados_alumno = [p.enunciado for p in modo_alumno.preguntas]
    assert enunciados_profesor == enunciados_alumno
    for p_prof, p_alum in zip(modo_profesor.preguntas, modo_alumno.preguntas):
        assert p_prof.opciones == p_alum.opciones
    assert modo_profesor.preambulo != modo_alumno.preambulo


def test_dos_examenes_misma_forma_misma_semilla_mismo_patron_de_barajado():
    examen_a = Examen(
        preambulo="PRE",
        preguntas=[
            Pregunta(
                enunciado="A1",
                opciones=[Opcion("a", False), Opcion("b", True), Opcion("c", False)],
            ),
            Pregunta(
                enunciado="A2",
                opciones=[Opcion("d", False), Opcion("e", True), Opcion("f", False)],
            ),
            Pregunta(
                enunciado="A3",
                opciones=[Opcion("g", False), Opcion("h", True), Opcion("i", False)],
            ),
        ],
        cierre="POST",
    )
    examen_b = Examen(
        preambulo="PRE",
        preguntas=[
            Pregunta(
                enunciado="B1",
                opciones=[Opcion("x", False), Opcion("y", True), Opcion("z", False)],
            ),
            Pregunta(
                enunciado="B2",
                opciones=[Opcion("j", False), Opcion("k", True), Opcion("l", False)],
            ),
            Pregunta(
                enunciado="B3",
                opciones=[Opcion("m", False), Opcion("n", True), Opcion("o", False)],
            ),
        ],
        cierre="POST",
    )
    baraj_a = barajar(examen_a, seed=42)
    baraj_b = barajar(examen_b, seed=42)
    posiciones_originales_a = ["A1", "A2", "A3"]
    posiciones_originales_b = ["B1", "B2", "B3"]
    posiciones_finales_a = [p.enunciado for p in baraj_a.preguntas]
    posiciones_finales_b = [p.enunciado for p in baraj_b.preguntas]
    permutacion_a = [posiciones_originales_a.index(e) for e in posiciones_finales_a]
    permutacion_b = [posiciones_originales_b.index(e) for e in posiciones_finales_b]
    assert permutacion_a == permutacion_b


def test_dos_examenes_distinta_forma_misma_semilla_pueden_diverger():
    examen_3_preguntas = Examen(
        preambulo="PRE",
        preguntas=[
            Pregunta(
                enunciado=f"P{i}",
                opciones=[Opcion("a", True), Opcion("b", False)],
            )
            for i in range(3)
        ],
        cierre="POST",
    )
    examen_5_preguntas = Examen(
        preambulo="PRE",
        preguntas=[
            Pregunta(
                enunciado=f"Q{i}",
                opciones=[Opcion("a", True), Opcion("b", False)],
            )
            for i in range(5)
        ],
        cierre="POST",
    )
    baraj_3 = barajar(examen_3_preguntas, seed=42)
    baraj_5 = barajar(examen_5_preguntas, seed=42)
    assert len(baraj_3.preguntas) == 3
    assert len(baraj_5.preguntas) == 5
