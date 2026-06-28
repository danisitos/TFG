from dataclasses import replace
from fisauto.examen import Examen

COMANDOS_BAJA_VISION = (
    "\n\\fontsize{14pt}{17pt}\\selectfont"
    "\n\\linespread{1.5}"
    "\n\\renewcommand{\\familydefault}{\\sfdefault}"
    "\n"
)


def adaptar(examen: Examen) -> Examen:
    pos = examen.preambulo.find(r"\begin{document}")
    if pos == -1:
        raise ValueError("No se encontró \\begin{document} en el preámbulo del examen.")
    
    pos += len(r"\begin{document}")
    preambulo_adaptado = examen.preambulo[:pos] + COMANDOS_BAJA_VISION + examen.preambulo[pos:]
    return replace(examen, preambulo=preambulo_adaptado)


