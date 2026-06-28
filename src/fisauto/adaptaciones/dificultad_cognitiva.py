from dataclasses import replace

from fisauto.examen import Examen
from fisauto.adaptaciones._llm_client import reformular

COMANDOS_DIF_COGNITIVA = (
    "\n"
    r"\renewcommand{\familydefault}{\sfdefault}"
    "\n"
    r"\fontsize{13pt}{16pt}\selectfont"
    "\n"
    r"\linespread{1.4}"
    "\n"
    r"\raggedright"
    "\n"
    r"\setlength{\parskip}{0.8em}"
    "\n"
    r"\setlist[enumerate]{itemsep=0.8em}"
    "\n"
)

INSTRUCCION_DIF_COGNITIVA = (
    "Simplifica el siguiente enunciado de examen siguiendo las directrices "
    "de lectura fácil: usa vocabulario común, frases cortas en orden "
    "sujeto-verbo-objeto, evita la voz pasiva y las negaciones dobles. "
    "Preserva intactos los términos técnicos, fórmulas y la información "
    "necesaria para responder. NO añadas comentarios ni explicaciones. "
    "Devuelve únicamente el enunciado simplificado."
)


UMBRAL_LONGITUD = 120


def adaptar(examen: Examen) -> Examen:
    # 1. Simplificación semántica de los enunciados medio-largos.
    preguntas_adaptadas = []
    for p in examen.preguntas:
        if len(p.enunciado) >= UMBRAL_LONGITUD:
            nuevo_enunciado = reformular(p.enunciado, INSTRUCCION_DIF_COGNITIVA)
            preguntas_adaptadas.append(replace(p, enunciado=nuevo_enunciado))
        else:
            preguntas_adaptadas.append(p)

    # 2. Intervenciones tipográficas: inyectar comandos en el preámbulo.
    pos = examen.preambulo.find(r"\begin{document}")
    if pos == -1:
        raise ValueError("No se encontró \\begin{document} en el preámbulo del examen.")
    pos += len(r"\begin{document}")
    preambulo_adaptado = (
        examen.preambulo[:pos] + COMANDOS_DIF_COGNITIVA + examen.preambulo[pos:]
    )

    return replace(examen, preambulo=preambulo_adaptado, preguntas=preguntas_adaptadas)
