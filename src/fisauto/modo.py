from dataclasses import replace

from fisauto.examen import Examen


COMANDO_PROFESOR = (
    r"\renewcommand{\correcta}[1]{\textbf{#1}}"
    "\n"
    r"\renewcommand{\correctaImg}[1]{{\setlength{\fboxsep}{1pt}\fbox{#1}}}"
)

COMANDO_ALUMNO = (
    r"\renewcommand{\correcta}[1]{#1}"
    "\n"
    r"\renewcommand{\correctaImg}[1]{#1}"
)


def aplicar_modo(examen: Examen, modo: str) -> Examen:
    if modo == "profesor":
        comando = COMANDO_PROFESOR
    elif modo == "alumno":
        comando = COMANDO_ALUMNO
    else:
        raise ValueError(f"Modo desconocido: {modo}. Usa 'profesor' o 'alumno'.")

    pos = examen.preambulo.find(r"\begin{document}")
    if pos == -1:
        raise ValueError("No se encontró \\begin{document} en el preámbulo del examen.")

    preambulo_modificado = (
        examen.preambulo[:pos] + comando + "\n" + examen.preambulo[pos:]
    )
    return replace(examen, preambulo=preambulo_modificado)
