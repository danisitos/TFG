from fisauto.barajar import barajar
from fisauto.examen import Examen
from fisauto.opcion import Opcion
from fisauto.pregunta import Pregunta


def test_barajar_con_una_sola_pregunta():
    op = Opcion("a", True)
    pregunta = Pregunta(enunciado="?", opciones=[op, Opcion("b", False)])
    examen = Examen(preambulo="PRE", preguntas=[pregunta], cierre="POST")
    resultado = barajar(examen, seed=1)
    assert len(resultado.preguntas) == 1
    assert resultado.preguntas[0].enunciado == "?"


def test_barajar_con_muchas_preguntas_path_testing():
    preguntas = []
    for i in range(20):
        op = Opcion(f"correcta_{i}", True)
        op_mala = Opcion(f"mala_{i}", False)
        preguntas.append(Pregunta(enunciado=f"P{i}", opciones=[op, op_mala]))
    examen = Examen(preambulo="PRE", preguntas=preguntas, cierre="POST")
    resultado = barajar(examen, seed=2)
    assert len(resultado.preguntas) == 20
    enunciados = {p.enunciado for p in resultado.preguntas}
    assert enunciados == {f"P{i}" for i in range(20)}


def test_barajar_con_pregunta_de_una_sola_opcion():
    op = Opcion("unica", True)
    pregunta = Pregunta(enunciado="?", opciones=[op])
    examen = Examen(preambulo="PRE", preguntas=[pregunta], cierre="POST")
    resultado = barajar(examen, seed=3)
    assert len(resultado.preguntas[0].opciones) == 1
    assert resultado.preguntas[0].opciones[0].contenido == "unica"
