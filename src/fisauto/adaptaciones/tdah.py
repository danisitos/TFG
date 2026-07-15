from dataclasses import replace

from fisauto.examen import Examen
from fisauto.adaptaciones._llm_client import reformular_con_validacion

COMANDOS_TDAH = (
    "\n"
    r"\sffamily"
    "\n"
    r"\linespread{1.3}\selectfont"
    "\n"
)

COMANDOS_TDAH_PREGUNTAS = (
    "\n"
    r"\setlength{\parskip}{0.7em}"
    "\n"
    r"\setlist[enumerate,2]{itemsep=0.6em}"
    "\n"
)

INSTRUCCION_TDAH = (
    "Eres un asistente que reformula enunciados de examen técnico (Ingeniería "
    "del Software, UML, casos de uso, etc.) para hacerlos más accesibles a "
    "personas con TDAH.\n\n"
    "REGLAS ESTRICTAS (no las violes):\n"
    "1. NO inventes información que no esté en el enunciado original.\n"
    "2. NO expandas el texto. La longitud final debe ser SIMILAR o MENOR "
    "a la original, NUNCA mayor.\n"
    "3. Si el enunciado original ya es corto y claro (menos de 2 frases), "
    "DEVUÉLVELO SIN CAMBIOS, tal cual.\n"
    "4. Conserva intactos: términos técnicos (UML, ERS, caso de uso, "
    "extend, include, etc.), nombres propios, fórmulas, números y todos "
    "los comandos LaTeX (\\includegraphics, \\begin, \\end, \\textbf, etc.).\n"
    "5. Solo divide frases si una frase tiene más de 25 palabras. Divídela "
    "en frases más cortas, manteniendo EXACTAMENTE el mismo significado.\n"
    "6. NO añadas explicaciones, comentarios, introducciones ni conclusiones.\n"
    "7. Devuelve SOLAMENTE el enunciado reformulado, sin comillas, sin "
    "encabezados, sin nada más.\n"
)

UMBRAL_LONGITUD = 150

def adaptar(examen: Examen) -> Examen:
    # 1. Reformulación semántica de los enunciados largos.
    preguntas_adaptadas = []
    for p in examen.preguntas:
        if len(p.enunciado) >= UMBRAL_LONGITUD:
            nuevo_enunciado = reformular_con_validacion(p.enunciado, INSTRUCCION_TDAH)
            preguntas_adaptadas.append(replace(p, enunciado=nuevo_enunciado))
        else:
            preguntas_adaptadas.append(p)

    pos = examen.preambulo.find(r"\begin{document}")
    if pos == -1:
        raise ValueError("No se encontró \\begin{document} en el preámbulo del examen.")
    pos += len(r"\begin{document}")

    pos_enum = examen.preambulo.find(r"\begin{enumerate}", pos)
    if pos_enum != -1:
        preambulo_adaptado = (
            examen.preambulo[:pos]
            + COMANDOS_TDAH
            + examen.preambulo[pos:pos_enum]
            + COMANDOS_TDAH_PREGUNTAS
            + examen.preambulo[pos_enum:]
        )
    else:
        preambulo_adaptado = (
            examen.preambulo[:pos] + COMANDOS_TDAH + COMANDOS_TDAH_PREGUNTAS + examen.preambulo[pos:]
        )

    return replace(examen, preambulo=preambulo_adaptado, preguntas=preguntas_adaptadas)
