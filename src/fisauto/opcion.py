from dataclasses import dataclass


@dataclass(frozen=True)
class Opcion:
    contenido: str
    es_correcta: bool

    def to_latex(self) -> str:
        if self.es_correcta:
            content = f"\\correcta{{{self.contenido}}}"
        else:
            content = self.contenido

        return content
