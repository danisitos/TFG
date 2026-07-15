from dataclasses import dataclass

from fisauto.pregunta import Pregunta


@dataclass(frozen=True)
class Examen:
    preambulo: str
    preguntas: list[Pregunta]
    cierre: str

    def to_latex(self) -> str:
        partes = [self.preambulo]
        for pregunta in self.preguntas:
            partes.append(pregunta.to_latex())
        partes.append(self.cierre)
        return "\n".join(partes)
