from dataclasses import replace

from fisauto.examen import Examen
from fisauto.adaptaciones._llm_client import reformular

COMANDOS_TDAH = (
    "\n"
    r"\renewcommand{\familydefault}{\sfdefault}"
    "\n"
    r"\linespread{1.3}"
    "\n"
    r"\setlength{\parskip}{0.7em}"
    "\n"
    r"\setlist[enumerate]{itemsep=0.6em}"
    "\n"
)

INSTRUCCION_TDAH = (
    "Reformula el siguiente enunciado de examen para que sea más fácil "
    "de procesar por una persona con TDAH: divide las frases largas en "
    "frases cortas y directas, elimina subordinadas innecesarias y "
    "preserva intactos los términos técnicos, fórmulas, nombres propios "
    "y la información necesaria para responder. NO añadas comentarios "
    "ni explicaciones. Devuelve únicamente el enunciado reformulado."
)

UMBRAL_LONGITUD = 150

def adaptar(examen: Examen) -> Examen:
    # 1. Reformulación semántica de los enunciados largos.
    preguntas_adaptadas = []
    for p in examen.preguntas:
        if len(p.enunciado) >= UMBRAL_LONGITUD:
            nuevo_enunciado = reformular(p.enunciado, INSTRUCCION_TDAH)
            preguntas_adaptadas.append(replace(p, enunciado=nuevo_enunciado))
        else:
            preguntas_adaptadas.append(p)

    # 2. Intervenciones tipográficas: inyectar comandos en el preámbulo.
    pos = examen.preambulo.find(r"\begin{document}")
    if pos == -1:
        raise ValueError("No se encontró \\begin{document} en el preámbulo del examen.")
    pos += len(r"\begin{document}")
    preambulo_adaptado = (
        examen.preambulo[:pos] + COMANDOS_TDAH + examen.preambulo[pos:]
    )

    return replace(examen, preambulo=preambulo_adaptado, preguntas=preguntas_adaptadas)
