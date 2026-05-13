from fisauto.opcion import Opcion


def test_opcion_correcta_se_envuelve_en_correcta():
    op = Opcion(contenido="hola", es_correcta=True)
    assert op.to_latex() == r"\correcta{hola}"


def test_opcion_incorrecta_devuelve_contenido_tal_cual():
    op = Opcion(contenido="hola", es_correcta=False)
    assert op.to_latex() == "hola"
