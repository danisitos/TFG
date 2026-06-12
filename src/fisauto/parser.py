from pathlib import Path
from fisauto.examen import Examen
from fisauto.pregunta import Pregunta


def parsear(ruta_tex: Path) -> Examen:
    content: str = ruta_tex.read_text(encoding="utf-8")
    index1 = content.find(r"\begin{document}")
    index2 = content.find(r"\end{document}")
    if index1==-1 or index2==-1:
        raise ValueError("El archivo no contiene \\begin{document} o \\end{document}")
    else:
        inicio_cuerpo = index1 + len(r"\begin{document}")
        cuerpo= content[inicio_cuerpo: index2]

    
    raise NotImplementedError("WIP")