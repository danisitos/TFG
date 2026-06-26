from pathlib import Path

import pytest

from fisauto.cli import main


# Para que los tests sean autónomos, escribimos un .tex mínimo en cada uno.
TEX_MINIMO = r"""\documentclass{article}
\usepackage{enumitem}
\newcommand{\correcta}[1]{\textbf{#1}}
\newcommand{\pregunta}[1][10]{\item}
\begin{document}
\begin{enumerate}
\pregunta ¿Capital de Francia?
  \begin{enumerate}[label=\alph*)]
    \item Berlín
    \item \correcta{París}
    \item Roma
    \item Madrid
  \end{enumerate}
\pregunta ¿2+2?
  \begin{enumerate}[label=\alph*)]
    \item 3
    \item \correcta{4}
    \item 5
    \item 6
  \end{enumerate}
\end{enumerate}
\end{document}
"""


def test_cli_genera_modelos(tmp_path: Path) -> None:
    entrada = tmp_path / "examen.tex"
    entrada.write_text(TEX_MINIMO, encoding="utf-8")
    salida = tmp_path / "out"

    codigo = main(
        [
            "--input", str(entrada),
            "--output-dir", str(salida),
            "--n-models", "3",
            "--seed", "42",
        ]
    )

    assert codigo == 0
    assert (salida / "modelo_0.tex").exists()
    assert (salida / "modelo_1.tex").exists()
    assert (salida / "modelo_2.tex").exists()


def test_cli_archivo_inexistente_devuelve_error(tmp_path: Path) -> None:
    codigo = main(
        [
            "--input", str(tmp_path / "no_existe.tex"),
            "--output-dir", str(tmp_path / "out"),
        ]
    )
    assert codigo == 1


def test_cli_n_models_invalido_devuelve_error(tmp_path: Path) -> None:
    entrada = tmp_path / "examen.tex"
    entrada.write_text(TEX_MINIMO, encoding="utf-8")

    codigo = main(
        [
            "--input", str(entrada),
            "--output-dir", str(tmp_path / "out"),
            "--n-models", "0",
        ]
    )
    assert codigo == 1


def test_cli_es_reproducible(tmp_path: Path) -> None:
    entrada = tmp_path / "examen.tex"
    entrada.write_text(TEX_MINIMO, encoding="utf-8")

    salida_1 = tmp_path / "out_1"
    salida_2 = tmp_path / "out_2"

    main([
        "--input", str(entrada),
        "--output-dir", str(salida_1),
        "--n-models", "2",
        "--seed", "7",
    ])
    main([
        "--input", str(entrada),
        "--output-dir", str(salida_2),
        "--n-models", "2",
        "--seed", "7",
    ])

    contenido_1a = (salida_1 / "modelo_0.tex").read_text(encoding="utf-8")
    contenido_2a = (salida_2 / "modelo_0.tex").read_text(encoding="utf-8")
    assert contenido_1a == contenido_2a

    contenido_1b = (salida_1 / "modelo_1.tex").read_text(encoding="utf-8")
    contenido_2b = (salida_2 / "modelo_1.tex").read_text(encoding="utf-8")
    assert contenido_1b == contenido_2b


def test_cli_tex_malformado_devuelve_error(tmp_path: Path) -> None:
    entrada = tmp_path / "malformado.tex"
    entrada.write_text("contenido sin begin document", encoding="utf-8")

    codigo = main(
        [
            "--input", str(entrada),
            "--output-dir", str(tmp_path / "out"),
        ]
    )
    assert codigo == 1
