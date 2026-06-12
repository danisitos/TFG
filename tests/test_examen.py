from fisauto.examen import Examen
from fisauto.opcion import Opcion
from fisauto.pregunta import Pregunta



def test_examen_prueba():
    op1= Opcion(contenido="puebea", es_correcta=True)
    op2= Opcion(contenido="mala", es_correcta=False)
    pregunta = Pregunta(
        enunciado="hola",
        opciones=[op1, op2],
        needspace=10,
        formato="lista",
        grid_ancho="0.38\\textwidth",
    )
    examen= Examen(preambulo="PRE",preguntas=[pregunta],cierre="POST")
    resultado= examen.to_latex()
    assert resultado.startswith("PRE")
    assert resultado.endswith("POST")
    assert "hola" in resultado