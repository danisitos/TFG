from fisauto.barajar import barajar
from fisauto.examen import Examen
from fisauto.opcion import Opcion
from fisauto.pregunta import Pregunta


def _examen_dummy() -> Examen:
    p1 = Pregunta(
        enunciado="¿2+2?",
        opciones=[
            Opcion("1", False),
            Opcion("2", False),
            Opcion("3", False),
            Opcion("4", True),
        ],
    )
    p2 = Pregunta(
        enunciado="¿Capital de Francia?",
        opciones=[
            Opcion("Berlín", False),
            Opcion("París", True),
            Opcion("Roma", False),
            Opcion("Madrid", False),
        ],
    )
    p3 = Pregunta(
        enunciado="¿Año de la Revolución Francesa?",
        opciones=[
            Opcion("1492", False),
            Opcion("1789", True),
            Opcion("1804", False),
            Opcion("1815", False),
        ],
    )
    return Examen(preambulo="PRE", preguntas=[p1, p2, p3], cierre="POST")


def test_barajar_misma_semilla_resultado_identico():
    examen = _examen_dummy()
    a = barajar(examen, seed=42)
    b = barajar(examen, seed=42)
    assert a.to_latex() == b.to_latex()


def test_barajar_semillas_distintas_resultados_distintos():
    examen = _examen_dummy()
    a = barajar(examen, seed=42)
    c = barajar(examen, seed=99)
    assert a.to_latex() != c.to_latex()


def test_barajar_no_muta_examen_original():
    examen = _examen_dummy()
    enunciados_originales = [p.enunciado for p in examen.preguntas]
    barajar(examen, seed=42)
    assert [p.enunciado for p in examen.preguntas] == enunciados_originales


def test_barajar_preserva_preambulo_y_cierre():
    examen = _examen_dummy()
    modelo = barajar(examen, seed=42)
    assert modelo.preambulo == examen.preambulo
    assert modelo.cierre == examen.cierre


def test_barajar_preserva_conjunto_de_preguntas():
    examen = _examen_dummy()
    modelo = barajar(examen, seed=42)
    enunciados_originales = {p.enunciado for p in examen.preguntas}
    enunciados_modelo = {p.enunciado for p in modelo.preguntas}
    assert enunciados_originales == enunciados_modelo


def test_barajar_preserva_correctas():
    examen = _examen_dummy()
    modelo = barajar(examen, seed=42)
    correctas_originales = {
        p.enunciado: next(o.contenido for o in p.opciones if o.es_correcta)
        for p in examen.preguntas
    }
    correctas_modelo = {
        p.enunciado: next(o.contenido for o in p.opciones if o.es_correcta)
        for p in modelo.preguntas
    }
    assert correctas_originales == correctas_modelo


def test_barajar_es_reproducible_byte_a_byte():
    examen = _examen_dummy()
    a = barajar(examen, seed=99).to_latex()
    b = barajar(examen, seed=99).to_latex()
    assert a == b


def test_barajar_cubre_todas_las_opciones_de_una_pregunta():
    examen = _examen_dummy()
    resultado = barajar(examen, seed=42)
    for p_orig in examen.preguntas:
        p_correspondiente = next(
            p for p in resultado.preguntas if p.enunciado == p_orig.enunciado
        )
        opciones_orig = {(o.contenido, o.es_correcta) for o in p_orig.opciones}
        opciones_baraj = {
            (o.contenido, o.es_correcta) for o in p_correspondiente.opciones
        }
        assert opciones_orig == opciones_baraj
