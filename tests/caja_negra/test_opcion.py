from fisauto.opcion import Opcion


def test_opcion_correcta_se_envuelve_en_correcta():
    op = Opcion(contenido="hola", es_correcta=True)
    assert op.to_latex() == r"\correcta{hola}"


def test_opcion_incorrecta_devuelve_contenido_tal_cual():
    op = Opcion(contenido="hola", es_correcta=False)
    assert op.to_latex() == "hola"


def test_opcion_correcta_con_imagen_usa_correctaimg():
    op = Opcion(contenido=r"\includegraphics{img.png}", es_correcta=True)
    assert op.to_latex() == r"\correctaImg{\includegraphics{img.png}}"


def test_opcion_correcta_con_imagen_y_texto_usa_correctaimg():
    op = Opcion(contenido=r"Diagrama: \includegraphics{d.png}", es_correcta=True)
    assert op.to_latex().startswith(r"\correctaImg{")


def test_opcion_incorrecta_con_imagen_devuelve_contenido_tal_cual():
    contenido = r"\includegraphics{img.png}"
    op = Opcion(contenido=contenido, es_correcta=False)
    assert op.to_latex() == contenido
