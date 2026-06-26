from fisauto.opcion import Opcion
from fisauto.parser import _extraer_opcion


def test_parser_extraer_opcion_simple_incorrecta():
    resultado = _extraer_opcion(" El caso de uso opcional")
    assert resultado == Opcion(contenido="El caso de uso opcional", es_correcta=False)


def test_parser_extraer_opcion_simple_correcta():
    resultado = _extraer_opcion(r" \correcta{El caso de uso opcional}")
    assert resultado == Opcion(contenido="El caso de uso opcional", es_correcta=True)


def test_parser_extraer_opcion_correcta_con_llaves_anidadas():
    resultado = _extraer_opcion(
        r" \correcta{\includegraphics[width=0.38\textwidth]{image/Imagen6b.jpg}}"
    )
    assert resultado == Opcion(
        contenido=r"\includegraphics[width=0.38\textwidth]{image/Imagen6b.jpg}",
        es_correcta=True,
    )
