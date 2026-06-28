import os

PREFIJO_SIMULACION = "[adaptado-simulado] "

def reformular(texto: str, instruccion: str) -> str:
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key:
        return _llamar_gemini(texto, instruccion, api_key)
    return _simular(texto)


def _llamar_gemini(texto: str, instruccion: str, api_key: str) -> str:
    try:
        import google.generativeai as genai
    except ImportError:
        return _simular(texto)

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        prompt = f"{instruccion}\n\n---\n\n{texto}"
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception:
        return _simular(texto)


def _simular(texto: str) -> str:
    """Modo simulación: devuelve el texto con un prefijo para evidenciar
    que la adaptación se aplicó (aunque sin llamar a un LLM real).
    """
    return PREFIJO_SIMULACION + texto
