from pathlib import Path

import pytest

from fisauto.cli import main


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


@pytest.fixture(autouse=True)
def desactivar_apis_llm(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


def _crear_examen(tmp_path: Path) -> Path:
    entrada = tmp_path / "examen.tex"
    entrada.write_text(TEX_MINIMO, encoding="utf-8")
    return entrada


def test_cli_genera_modelos_con_flujo_basico(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "3",
        "--seed", "42",
    ])
    assert codigo == 0
    archivos = list(salida.glob("examen_*.tex"))
    assert len(archivos) == 3


def test_cli_crea_carpeta_de_salida_si_no_existe(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "carpeta_inexistente"
    assert not salida.exists()
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "1",
    ])
    assert codigo == 0
    assert salida.exists()


def test_cli_n_models_cero_devuelve_error(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(tmp_path / "out"),
        "--n-models", "0",
    ])
    assert codigo == 1


def test_cli_n_models_uno_es_valido(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "1",
    ])
    assert codigo == 0
    assert len(list(salida.glob("examen_*.tex"))) == 1


def test_cli_n_models_dos_es_valido(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "2",
    ])
    assert codigo == 0
    assert len(list(salida.glob("examen_*.tex"))) == 2


def test_cli_n_models_nominal_50_es_valido(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "50",
    ])
    assert codigo == 0
    assert len(list(salida.glob("examen_*.tex"))) == 50


def test_cli_n_models_alto_100_es_valido(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "100",
    ])
    assert codigo == 0
    assert len(list(salida.glob("examen_*.tex"))) == 100


def test_cli_n_models_muy_alto_101_es_valido(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "101",
    ])
    assert codigo == 0
    assert len(list(salida.glob("examen_*.tex"))) == 101


def test_cli_n_models_negativo_devuelve_error(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(tmp_path / "out"),
        "--n-models", "-1",
    ])
    assert codigo == 1


def test_cli_seed_cero_es_valido(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--seed", "0",
        "--n-models", "1",
    ])
    assert codigo == 0
    assert (salida / "examen_0_seed0.tex").exists()


def test_cli_seed_uno_es_valido(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--seed", "1",
        "--n-models", "1",
    ])
    assert codigo == 0


def test_cli_seed_nominal_42_es_valido(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--seed", "42",
        "--n-models", "1",
    ])
    assert codigo == 0


def test_cli_seed_negativo_es_valido(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--seed", "-1",
        "--n-models", "1",
    ])
    assert codigo == 0


def test_cli_seed_grande_es_valido(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--seed", "2147483647",
        "--n-models", "1",
    ])
    assert codigo == 0


def test_cli_seed_omitido_se_autogenera(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "1",
    ])
    assert codigo == 0
    archivos = list(salida.glob("examen_0_seed*.tex"))
    assert len(archivos) == 1


def test_cli_archivo_inexistente_devuelve_error(tmp_path: Path):
    codigo = main([
        "--input", str(tmp_path / "no_existe.tex"),
        "--output-dir", str(tmp_path / "out"),
    ])
    assert codigo == 1


def test_cli_tex_malformado_devuelve_error(tmp_path: Path):
    entrada = tmp_path / "malformado.tex"
    entrada.write_text("contenido sin begin document", encoding="utf-8")
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(tmp_path / "out"),
    ])
    assert codigo == 1


def test_cli_directorio_como_input_devuelve_error(tmp_path: Path):
    directorio = tmp_path / "soy_un_directorio"
    directorio.mkdir()
    codigo = main([
        "--input", str(directorio),
        "--output-dir", str(tmp_path / "out"),
    ])
    assert codigo == 1


def test_cli_es_reproducible_con_misma_semilla(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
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
    for nombre in ["examen_0_seed7.tex", "examen_1_seed8.tex"]:
        c1 = (salida_1 / nombre).read_text(encoding="utf-8")
        c2 = (salida_2 / nombre).read_text(encoding="utf-8")
        assert c1 == c2


def test_cli_semillas_distintas_producen_resultados_distintos(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida_1 = tmp_path / "out_1"
    salida_2 = tmp_path / "out_2"
    main([
        "--input", str(entrada),
        "--output-dir", str(salida_1),
        "--n-models", "1",
        "--seed", "7",
    ])
    main([
        "--input", str(entrada),
        "--output-dir", str(salida_2),
        "--n-models", "1",
        "--seed", "99",
    ])
    c1 = (salida_1 / "examen_0_seed7.tex").read_text(encoding="utf-8")
    c2 = (salida_2 / "examen_0_seed99.tex").read_text(encoding="utf-8")
    assert c1 != c2


def test_cli_con_adaptacion_baja_vision(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "1",
        "--adaptacion", "baja_vision",
    ])
    assert codigo == 0
    contenido = list(salida.glob("examen_*.tex"))[0].read_text(encoding="utf-8")
    assert r"\fontsize" in contenido


def test_cli_con_adaptacion_dislexia(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "1",
        "--adaptacion", "dislexia",
    ])
    assert codigo == 0
    contenido = list(salida.glob("examen_*.tex"))[0].read_text(encoding="utf-8")
    assert r"\raggedright" in contenido


def test_cli_con_adaptacion_tdah_en_simulacion(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "1",
        "--adaptacion", "tdah",
    ])
    assert codigo == 0


def test_cli_con_adaptacion_invalida_es_rechazada_por_argparse(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    with pytest.raises(SystemExit):
        main([
            "--input", str(entrada),
            "--output-dir", str(tmp_path / "out"),
            "--adaptacion", "valor_inexistente",
        ])


def test_cli_modo_profesor_inyecta_textbf(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "1",
        "--modo", "profesor",
    ])
    assert codigo == 0
    contenido = list(salida.glob("examen_*.tex"))[0].read_text(encoding="utf-8")
    assert r"\renewcommand{\correcta}[1]{\textbf{#1}}" in contenido


def test_cli_modo_alumno_inyecta_identidad(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "1",
        "--modo", "alumno",
    ])
    assert codigo == 0
    contenido = list(salida.glob("examen_*.tex"))[0].read_text(encoding="utf-8")
    assert r"\renewcommand{\correcta}[1]{#1}" in contenido


def test_cli_modo_ambas_genera_dos_archivos_por_modelo(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "2",
        "--modo", "ambas",
    ])
    assert codigo == 0
    profesor_files = list(salida.glob("examen_*_profesor.tex"))
    alumno_files = list(salida.glob("examen_*_alumno.tex"))
    assert len(profesor_files) == 2
    assert len(alumno_files) == 2


def test_cli_nombre_incluye_sufijo_de_adaptacion(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "1",
        "--seed", "42",
        "--adaptacion", "dislexia",
    ])
    assert codigo == 0
    assert (salida / "examen_0_seed42_dislexia.tex").exists()


def test_cli_sin_adaptacion_no_anade_sufijo(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "1",
        "--seed", "42",
    ])
    assert codigo == 0
    assert (salida / "examen_0_seed42.tex").exists()


def test_cli_ejecuciones_con_y_sin_adaptacion_no_se_pisan(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "1",
        "--seed", "42",
    ])
    main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "1",
        "--seed", "42",
        "--adaptacion", "baja_vision",
    ])
    assert (salida / "examen_0_seed42.tex").exists()
    assert (salida / "examen_0_seed42_baja_vision.tex").exists()


def test_cli_combinacion_completa_funciona(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "4",
        "--seed", "100",
        "--adaptacion", "dislexia",
        "--modo", "ambas",
    ])
    assert codigo == 0
    archivos = list(salida.glob("examen_*.tex"))
    assert len(archivos) == 8


def test_cli_genera_historial_csv(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "1",
        "--seed", "42",
    ])
    historial = salida / "_historial.csv"
    assert historial.exists()
    contenido = historial.read_text(encoding="utf-8")
    assert "fecha" in contenido
    assert "42" in contenido


def test_cli_historial_acumula_ejecuciones(tmp_path: Path):
    entrada = _crear_examen(tmp_path)
    salida = tmp_path / "out"
    main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "1",
        "--seed", "1",
    ])
    main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "1",
        "--seed", "2",
    ])
    historial = (salida / "_historial.csv").read_text(encoding="utf-8")
    lineas = [l for l in historial.split("\n") if l.strip()]
    assert len(lineas) == 3


def test_cli_prefix_por_defecto_usa_nombre_del_examen(tmp_path: Path):
    entrada = tmp_path / "mi_examen.tex"
    entrada.write_text(TEX_MINIMO, encoding="utf-8")
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "1",
        "--seed", "42",
    ])
    assert codigo == 0
    assert (salida / "mi_examen_0_seed42.tex").exists()


def test_cli_prefix_explicito_sobreescribe_el_nombre_del_examen(tmp_path: Path):
    entrada = tmp_path / "mi_examen.tex"
    entrada.write_text(TEX_MINIMO, encoding="utf-8")
    salida = tmp_path / "out"
    codigo = main([
        "--input", str(entrada),
        "--output-dir", str(salida),
        "--n-models", "1",
        "--seed", "42",
        "--prefix", "custom",
    ])
    assert codigo == 0
    assert (salida / "custom_0_seed42.tex").exists()
    assert not (salida / "mi_examen_0_seed42.tex").exists()


def test_cli_examenes_distintos_con_misma_semilla_no_colisionan(tmp_path: Path):
    examen_a = tmp_path / "examen_a.tex"
    examen_b = tmp_path / "examen_b.tex"
    examen_a.write_text(TEX_MINIMO, encoding="utf-8")
    examen_b.write_text(TEX_MINIMO, encoding="utf-8")
    salida = tmp_path / "out"

    main([
        "--input", str(examen_a),
        "--output-dir", str(salida),
        "--n-models", "1",
        "--seed", "42",
    ])
    main([
        "--input", str(examen_b),
        "--output-dir", str(salida),
        "--n-models", "1",
        "--seed", "42",
    ])
    assert (salida / "examen_a_0_seed42.tex").exists()
    assert (salida / "examen_b_0_seed42.tex").exists()
