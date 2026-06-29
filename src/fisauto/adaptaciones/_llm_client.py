import os
import re
import sys

PREFIJO_SIMULACION = "[adaptado-simulado] "

UMBRAL_SIMILITUD_JACCARD = 0.3

MAX_INTENTOS_REFORMULACION = 2

MODELO_GROQ = "llama-3.3-70b-versatile"
MODELO_GEMINI = "gemini-2.0-flash-lite"


def reformular(texto: str, instruccion: str) -> str:
    # Preferencia 1: Groq
    groq_key = os.environ.get("GROQ_API_KEY")
    if groq_key:
        resultado = _llamar_groq(texto, instruccion, groq_key)
        if resultado is not None:
            return resultado

    # Preferencia 2: Google Gemini.
    gemini_key = os.environ.get("GEMINI_API_KEY")
    if gemini_key:
        resultado = _llamar_gemini(texto, instruccion, gemini_key)
        if resultado is not None:
            return resultado

    # Fallback final: simulación.
    return _simular(texto)


def _llamar_groq(texto: str, instruccion: str, api_key: str) -> str | None:
    try:
        from groq import Groq
    except ImportError as e:
        if os.environ.get("FISAUTO_LLM_DEBUG"):
            print(f"[LLM debug] SDK 'groq' no instalada: {e}", file=sys.stderr)
        return None

    try:
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model=MODELO_GROQ,
            messages=[
                {"role": "system", "content": instruccion},
                {"role": "user", "content": texto},
            ],
            temperature=0.2,
            top_p=0.8,
            max_tokens=500,
        )
        return (response.choices[0].message.content or "").strip()
    except Exception as e:
        if os.environ.get("FISAUTO_LLM_DEBUG"):
            print(f"[LLM debug] llamada a Groq falló: {type(e).__name__}: {e}", file=sys.stderr)
        return None


def _llamar_gemini(texto: str, instruccion: str, api_key: str) -> str | None:
    try:
        from google import genai
    except ImportError as e:
        if os.environ.get("FISAUTO_LLM_DEBUG"):
            print(f"[LLM debug] SDK 'google-genai' no instalada: {e}", file=sys.stderr)
        return None

    try:
        from google.genai import types as genai_types

        client = genai.Client(api_key=api_key)
        prompt = f"{instruccion}\n\n---\n\n{texto}"
        response = client.models.generate_content(
            model=MODELO_GEMINI,
            contents=prompt,
            config=genai_types.GenerateContentConfig(
                temperature=0.2,
                top_p=0.8,
                max_output_tokens=500,
            ),
        )
        return (response.text or "").strip()
    except Exception as e:
        if os.environ.get("FISAUTO_LLM_DEBUG"):
            print(f"[LLM debug] llamada a Gemini falló: {type(e).__name__}: {e}", file=sys.stderr)
        return None


def _simular(texto: str) -> str:
    """Modo simulación: devuelve el texto con un prefijo para evidenciar
    que la adaptación se aplicó (aunque sin llamar a un LLM real).
    """
    return PREFIJO_SIMULACION + texto


def _tokenizar(texto: str) -> set[str]:
    palabras = re.findall(r"\w+", texto.lower(), flags=re.UNICODE)
    return {p for p in palabras if len(p) > 3}


def _similitud_jaccard(texto_a: str, texto_b: str) -> float:
    tokens_a = _tokenizar(texto_a)
    tokens_b = _tokenizar(texto_b)
    if not tokens_a and not tokens_b:
        return 0.0
    interseccion = tokens_a & tokens_b
    union = tokens_a | tokens_b
    return len(interseccion) / len(union) if union else 0.0


def reformular_con_validacion(texto: str, instruccion: str) -> str:
    mejor_resultado = texto 
    mejor_similitud = -1.0

    for intento in range(MAX_INTENTOS_REFORMULACION):
        candidato = reformular(texto, instruccion)
        if candidato.startswith(PREFIJO_SIMULACION):
            return candidato
        similitud = _similitud_jaccard(texto, candidato)
        if similitud > mejor_similitud:
            mejor_resultado = candidato
            mejor_similitud = similitud
        if similitud >= UMBRAL_SIMILITUD_JACCARD:
            return candidato
        if os.environ.get("FISAUTO_LLM_DEBUG"):
            print(
                f"[LLM debug] reformulación rechazada por baja similitud "
                f"({similitud:.2f} < {UMBRAL_SIMILITUD_JACCARD}), "
                f"intento {intento + 1}/{MAX_INTENTOS_REFORMULACION}",
                file=sys.stderr,
            )

    if mejor_similitud < UMBRAL_SIMILITUD_JACCARD:
        if os.environ.get("FISAUTO_LLM_DEBUG"):
            print(
                f"[LLM debug] tras {MAX_INTENTOS_REFORMULACION} intentos, "
                f"se devuelve el original (mejor similitud: {mejor_similitud:.2f})",
                file=sys.stderr,
            )
        return texto
    return mejor_resultado
