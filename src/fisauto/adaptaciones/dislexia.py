from dataclasses import replace

from fisauto.examen import Examen

COMANDOS_DISLEXIA = (
    "\n"
    r"\renewcommand{\familydefault}{\sfdefault}"
    "\n"
    r"\linespread{1.4}"
    "\n"
    r"\raggedright"
    "\n"
    r"\setlength{\parindent}{0pt}"
    "\n"
)


def adaptar(examen: Examen) -> Examen:
    pos = examen.preambulo.find(r"\begin{document}")
    if pos == -1:
        raise ValueError("No se encontró \\begin{document} en el preámbulo del examen.")

    pos += len(r"\begin{document}")
    preambulo_adaptado = (
        examen.preambulo[:pos] + COMANDOS_DISLEXIA + examen.preambulo[pos:]
    )
    return replace(examen, preambulo=preambulo_adaptado)
