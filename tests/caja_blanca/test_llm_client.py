from fisauto.adaptaciones import _llm_client
from fisauto.adaptaciones._llm_client import (
    PREFIJO_SIMULACION,
    UMBRAL_SIMILITUD_JACCARD,
    _similitud_jaccard,
    _simular,
    _tokenizar,
    reformular,
    reformular_con_validacion,
)


def test_tokenizar_descarta_palabras_cortas():
    tokens = _tokenizar("el gato come pescado en la mesa")
    assert "gato" in tokens
    assert "come" in tokens
    assert "pescado" in tokens
    assert "mesa" in tokens
    assert "el" not in tokens
    assert "en" not in tokens
    assert "la" not in tokens


def test_tokenizar_es_case_insensitive():
    tokens = _tokenizar("CASA casa Casa")
    assert tokens == {"casa"}


def test_tokenizar_ignora_puntuacion():
    tokens = _tokenizar("hola, mundo! ¿qué tal?")
    assert "hola" in tokens
    assert "mundo" in tokens


def test_tokenizar_texto_vacio_devuelve_set_vacio():
    assert _tokenizar("") == set()


def test_similitud_textos_identicos_es_uno():
    sim = _similitud_jaccard("hola mundo cruel", "hola mundo cruel")
    assert sim == 1.0


def test_similitud_textos_completamente_distintos_es_baja():
    sim = _similitud_jaccard(
        "matematicas algebra ecuaciones",
        "filosofia kantiana metafisica",
    )
    assert sim < 0.1


def test_similitud_textos_vacios_es_cero():
    assert _similitud_jaccard("", "") == 0.0


def test_similitud_texto_vacio_contra_texto_no_vacio_es_cero():
    assert _similitud_jaccard("", "hola mundo") == 0.0


def test_similitud_caso_real_alucinacion_es_baja():
    original = (
        "Una aplicacion de vehiculos de transporte con conductor VTC "
        "como Uber Cabify permite realizar los cobros a los usuarios "
        "tras finalizar cada viaje con su tarjeta debito o credito"
    )
    alucinado = (
        "Tras el lanzamiento de un software de registro de tiempo "
        "para el sector de la construccion la adopcion fue inmediata "
        "y la nueva legislacion sobre pausas obligatorias mostro carencia"
    )
    sim = _similitud_jaccard(original, alucinado)
    assert sim < UMBRAL_SIMILITUD_JACCARD


def test_similitud_caso_real_buena_reformulacion_es_alta():
    original = (
        "Se pretende modelar un sistema en el que existen libros "
        "que pueden ser fisicos o audiolibros"
    )
    reformulado = "Se pretende modelar un sistema con libros fisicos o audiolibros"
    sim = _similitud_jaccard(original, reformulado)
    assert sim >= UMBRAL_SIMILITUD_JACCARD


def test_simular_devuelve_texto_con_prefijo():
    resultado = _simular("texto original")
    assert resultado.startswith(PREFIJO_SIMULACION)
    assert "texto original" in resultado


def test_reformular_sin_keys_cae_en_simulacion(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    resultado = reformular("texto", "instruccion")
    assert resultado.startswith(PREFIJO_SIMULACION)


def test_reformular_con_validacion_acepta_buena_similitud(monkeypatch):
    contador = {"llamadas": 0}

    def fake_reformular(texto, instruccion):
        contador["llamadas"] += 1
        return "Se pretende modelar un sistema con libros fisicos audiolibros"

    monkeypatch.setattr(_llm_client, "reformular", fake_reformular)
    resultado = reformular_con_validacion(
        "Se pretende modelar un sistema en el que existen libros fisicos o audiolibros",
        "instruccion",
    )
    assert contador["llamadas"] == 1
    assert resultado == "Se pretende modelar un sistema con libros fisicos audiolibros"


def test_reformular_con_validacion_reintenta_ante_alucinacion(monkeypatch):
    llamadas = []

    def fake_reformular(texto, instruccion):
        llamadas.append(len(llamadas))
        if len(llamadas) == 1:
            return "Galaxia espiral con millones de estrellas brillantes"
        return "Texto reformulado fielmente sobre matematicas algebra ecuaciones"

    monkeypatch.setattr(_llm_client, "reformular", fake_reformular)
    resultado = reformular_con_validacion(
        "Texto original sobre matematicas algebra ecuaciones",
        "instruccion",
    )
    assert len(llamadas) == 2
    assert "matematicas" in resultado.lower()


def test_reformular_con_validacion_devuelve_original_si_todos_intentos_alucinan(
    monkeypatch,
):
    def fake_reformular(texto, instruccion):
        return "texto basura completamente sin relacion alguna con el original"

    monkeypatch.setattr(_llm_client, "reformular", fake_reformular)
    original = "matematicas algebra ecuaciones lineales calculo derivadas"
    resultado = reformular_con_validacion(original, "instruccion")
    assert resultado == original


def test_reformular_con_validacion_simulacion_no_reintenta(monkeypatch):
    contador = {"llamadas": 0}

    def fake_reformular(texto, instruccion):
        contador["llamadas"] += 1
        return PREFIJO_SIMULACION + texto

    monkeypatch.setattr(_llm_client, "reformular", fake_reformular)
    resultado = reformular_con_validacion("texto", "instruccion")
    assert contador["llamadas"] == 1
    assert resultado.startswith(PREFIJO_SIMULACION)
