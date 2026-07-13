from dataclasses import replace

from fisauto.examen import Examen
from fisauto.adaptaciones._llm_client import reformular_con_validacion

COMANDOS_DIF_COGNITIVA = (
    "\n"
    r"\sffamily"
    "\n"
    r"\fontsize{13pt}{16pt}\selectfont"
    "\n"
    r"\linespread{1.4}"
    "\n"
    r"\raggedright"
    "\n"
)

COMANDOS_DIF_COGNITIVA_PREGUNTAS = (
    "\n"
    r"\setlength{\parskip}{0.8em}"
    "\n"
    r"\setlist[enumerate,2]{itemsep=0.8em}"
    "\n"
)

INSTRUCCION_DIF_COGNITIVA = (
    "Eres un asistente que simplifica enunciados de examen técnico siguiendo "
    "las directrices de lectura fácil (Inclusion Europe), para personas con "
    "dificultades cognitivas.\n\n"
    "REGLAS ESTRICTAS (no las violes):\n"
    "1. NO inventes información que no esté en el enunciado original.\n"
    "2. NO expandas el texto. La longitud final debe ser SIMILAR o MENOR "
    "a la original, NUNCA mayor.\n"
    "3. Si el enunciado original ya es corto y claro (menos de 2 frases), "
    "DEVUÉLVELO SIN CAMBIOS, tal cual.\n"
    "4. Conserva intactos: términos técnicos (UML, ERS, caso de uso, "
    "extend, include, etc.), nombres propios, fórmulas, números y todos "
    "los comandos LaTeX (\\includegraphics, \\begin, \\end, \\textbf, etc.).\n"
    "5. Usa vocabulario común y frases en orden sujeto-verbo-objeto.\n"
    "6. Evita la voz pasiva y las negaciones dobles.\n"
    "7. NO añadas explicaciones, comentarios, introducciones ni conclusiones.\n"
    "8. Devuelve SOLAMENTE el enunciado simplificado, sin comillas, sin "
    "encabezados, sin nada más.\n"
)


UMBRAL_LONGITUD = 120


def adaptar(examen: Examen) -> Examen:
    # 1. Simplificación semántica de los enunciados medio-largos.
    preguntas_adaptadas = []
    for p in examen.preguntas:
        if len(p.enunciado) >= UMBRAL_LONGITUD:
            nuevo_enunciado = reformular_con_validacion(p.enunciado, INSTRUCCION_DIF_COGNITIVA)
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
            + COMANDOS_DIF_COGNITIVA
            + examen.preambulo[pos:pos_enum]
            + COMANDOS_DIF_COGNITIVA_PREGUNTAS
            + examen.preambulo[pos_enum:]
        )
    else:
        preambulo_adaptado = (
            examen.preambulo[:pos] + COMANDOS_DIF_COGNITIVA + COMANDOS_DIF_COGNITIVA_PREGUNTAS + examen.preambulo[pos:]
        )

    return replace(examen, preambulo=preambulo_adaptado, preguntas=preguntas_adaptadas)
