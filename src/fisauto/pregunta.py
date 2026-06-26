from dataclasses import dataclass
from typing import Literal

from fisauto.opcion import Opcion

# Los dos modos de renderizado de opciones que soporta la plantilla.
FormatoOpciones = Literal["lista", "grid"]


@dataclass(frozen=True)
class Pregunta:

    enunciado: str
    opciones: list[Opcion]
    needspace: int = 10
    formato: FormatoOpciones = "lista"
    grid_ancho: str = "0.38\\textwidth"

    def to_latex(self) -> str:

        partes = [f"\\pregunta[{self.needspace}] {self.enunciado.strip()}"]

        if self.formato == "lista":
            partes.append("  \\begin{enumerate}[label=\\alph*)]")
            for opcion in self.opciones:
                partes.append(f"    \\item {opcion.to_latex()}")
            partes.append("  \\end{enumerate}")
        else:  # grid
            partes.append(f"  \\opcionesGrid{{{self.grid_ancho}}}")
            for opcion in self.opciones:
                partes.append(f"    {{{opcion.to_latex()}}}")

        return "\n".join(partes)
