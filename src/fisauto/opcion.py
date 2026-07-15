from dataclasses import dataclass


@dataclass(frozen=True)
class Opcion:
    contenido: str
    es_correcta: bool

    def to_latex(self) -> str:
        if not self.es_correcta:
            return self.contenido
        if r"\includegraphics" in self.contenido:
            return f"\\correctaImg{{{self.contenido}}}"
        return f"\\correcta{{{self.contenido}}}"
