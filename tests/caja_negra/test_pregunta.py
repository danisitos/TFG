from fisauto.pregunta import Pregunta
from fisauto.opcion import Opcion


def test_preguntaLista():
    ops = list[Opcion]
    op1 = Opcion(contenido="primera", es_correcta=False)
    op2 = Opcion(contenido="segunda", es_correcta=False)
    op3 = Opcion(contenido="tercera", es_correcta=True)
    op4 = Opcion(contenido="cuarta", es_correcta=False)
    pregunta = Pregunta(
        enunciado="hola",
        opciones=[op1, op2, op3, op4],
        needspace=10,
        formato="lista",
        grid_ancho="0.38\\textwidth",
    )
    resultado = pregunta.to_latex()
    assert resultado.startswith(r"\pregunta[10]")
    assert r"\begin{enumerate}[label=\alph*)]" in resultado
    assert r"\end{enumerate}" in resultado
    assert r"\correcta{tercera}" in resultado
    print(resultado)


def test_preguntaGrid():
    ops = list[Opcion]
    op1 = Opcion(contenido="primera.png", es_correcta=False)
    op2 = Opcion(contenido="segunda.png", es_correcta=False)
    op3 = Opcion(contenido="tercera.png", es_correcta=True)
    op4 = Opcion(contenido="cuarta.png", es_correcta=False)
    pregunta = Pregunta(
        enunciado="hola",
        opciones=[op1, op2, op3, op4],
        needspace=10,
        formato="grid",
        grid_ancho="0.30\\textwidth",
    )
    resultado = pregunta.to_latex()
    assert r"\opcionesGrid{0.30\textwidth}" in resultado
    assert r"\begin{enumerate}" not in resultado
    print(resultado)


def test_Needspace():
    ops = list[Opcion]
    op1 = Opcion(contenido="primera.png", es_correcta=False)
    op2 = Opcion(contenido="segunda.png", es_correcta=False)
    op3 = Opcion(contenido="tercera.png", es_correcta=True)
    op4 = Opcion(contenido="cuarta.png", es_correcta=False)
    pregunta = Pregunta(
        enunciado="hola",
        opciones=[op1, op2, op3, op4],
        needspace=14,
        formato="grid",
        grid_ancho="0.38\\textwidth",
    )
    resultado = pregunta.to_latex()
    assert resultado.startswith(r"\pregunta[14]")
    print(resultado)
