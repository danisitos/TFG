"""Interfaz de línea de comandos de fisauto.

Capa de aplicación. Orquesta el flujo de uso:
  1. Lee argumentos desde la línea de comandos.
  2. Carga el .tex de entrada con parsear.
  3. Genera N modelos llamando a barajar con subsemilla seed+i.
  4. Escribe cada modelo al disco.

No contiene lógica de dominio: solo conecta el dominio con el sistema operativo.

Uso típico:
    python -m fisauto --input examen.tex --output-dir out --n-models 4 --seed 42 --modo ambas

Opciones:
    --input       Archivo .tex de entrada (obligatorio).
    --output-dir  Carpeta de salida. Se crea si no existe. Por defecto: ./out.
    --n-models    Número de modelos a generar. Por defecto: 4.
    --seed        Semilla base. Cada modelo i usa seed + i. Si no se indica, se genera
                  a partir del timestamp actual (mostrada en salida para reproducir).
    --prefix      Prefijo del nombre de archivo de cada modelo. Por defecto: el nombre del
                  fichero de entrada sin extensión (evita colisiones entre exámenes distintos).
    --adaptacion  Adaptación a aplicar (baja_vision, dislexia, tdah, dificultad_cognitiva).
                  Opcional. Si no se indica, los modelos se generan sin adaptación.
    --modo        Modo de renderizado de la opción correcta: 'profesor' (la correcta en negrita), 'alumno' (indistinguible), 'ambas' (genera ambas versiones de cada modelo). 
                  Por defecto: profesor.
"""

import argparse
import csv
import sys
import time
from datetime import datetime
from pathlib import Path

from fisauto.barajar import barajar
from fisauto.parser import parsear
from fisauto.modo import aplicar_modo
from fisauto.adaptaciones import baja_vision, dislexia, tdah, dificultad_cognitiva
from fisauto.adaptaciones._llm_client import PREFIJO_SIMULACION


ADAPTACIONES_VALIDAS = ("baja_vision", "dislexia", "tdah", "dificultad_cognitiva")

ADAPTACIONES = {
    "baja_vision": baja_vision.adaptar,
    "dislexia": dislexia.adaptar,
    "tdah": tdah.adaptar,
    "dificultad_cognitiva": dificultad_cognitiva.adaptar,
}

MODOS_VALIDOS = ("profesor", "alumno", "ambas")

NOMBRE_HISTORIAL = "_historial.csv"
COLUMNAS_HISTORIAL = [
    "fecha",
    "archivo_entrada",
    "semilla_base",
    "n_modelos",
    "adaptacion",
    "modo",
    "archivos_generados",
]


def _registrar_ejecucion(
    output_dir: Path,
    input_path: Path,
    seed: int,
    n_models: int,
    adaptacion: str | None,
    modo: str,
    archivos_generados: list[str],
) -> Path:

    historial = output_dir / NOMBRE_HISTORIAL
    existe = historial.exists()
    with historial.open("a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        if not existe:
            writer.writerow(COLUMNAS_HISTORIAL)
        writer.writerow(
            [
                datetime.now().isoformat(timespec="seconds"),
                input_path.name,
                seed,
                n_models,
                adaptacion or "(ninguna)",
                modo,
                "; ".join(archivos_generados),
            ]
        )
    return historial


def _construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fisauto",
        description=(
            "Genera modelos aleatorios de examen reproducibles a partir de un .tex "
            "de referencia, con soporte opcional para adaptaciones a necesidades especiales."
        ),
    )
    parser.add_argument(
        "--input",
        required=True,
        type=Path,
        help="Archivo .tex de entrada (obligatorio).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("out"),
        help="Carpeta de salida. Se crea si no existe. Por defecto: ./out",
    )
    parser.add_argument(
        "--n-models",
        type=int,
        default=4,
        help="Número de modelos a generar. Por defecto: 4.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help=(
            "Semilla base. Cada modelo i usa seed + i. "
            "Si no se indica, se genera automáticamente a partir del timestamp "
            "(garantiza variedad entre ejecuciones sin riesgo de solapamiento). "
            "Apunta la semilla mostrada si quieres reproducir el examen idéntico."
        ),
    )
    parser.add_argument(
        "--prefix",
        type=str,
        default=None,
        help=(
            "Prefijo del nombre de archivo de cada modelo. "
            "Si no se indica, se usa el nombre del fichero de entrada sin extensión "
            "(por ejemplo, main_cultura.tex → main_cultura_0_seed42.tex). "
            "Así, dos ejecuciones sobre exámenes distintos con la misma semilla "
            "no producen ficheros con el mismo nombre."
        ),
    )
    parser.add_argument(
        "--adaptacion",
        type=str,
        choices=ADAPTACIONES_VALIDAS,
        default=None,
        help=(
            "Adaptación a aplicar a todos los modelos generados. "
            "Si no se indica, los modelos no se adaptan."
        ),
    )
    parser.add_argument(
        "--modo",
        type=str,
        choices=MODOS_VALIDOS,
        default="profesor",
        help=(
            "Modo de renderizado de la opción correcta: "
            "'profesor' (la correcta en negrita), "
            "'alumno' (indistinguible), "
            "'ambas' (genera ambas versiones de cada modelo). "
            "Por defecto: profesor."
        ),
    )
    return parser


def _validar_args(args: argparse.Namespace) -> None:
    if not args.input.exists():
        raise FileNotFoundError(f"No existe el archivo de entrada: {args.input}")
    if not args.input.is_file():
        raise ValueError(f"La ruta de entrada no es un fichero: {args.input}")
    if args.n_models <= 0:
        raise ValueError(f"--n-models debe ser >= 1 (recibido: {args.n_models})")


def main(argv: list[str] | None = None) -> int:
    parser = _construir_parser()
    args = parser.parse_args(argv)

    try:
        _validar_args(args)
    except (FileNotFoundError, ValueError) as e:
        print(f"Error de argumentos: {e}", file=sys.stderr)
        return 1

    # 1. Parsear el examen original
    try:
        examen_original = parsear(args.input)
    except ValueError as e:
        print(f"Error al parsear {args.input}: {e}", file=sys.stderr)
        return 1

    # 2. Crear carpeta de salida si no existe
    args.output_dir.mkdir(parents=True, exist_ok=True)

    # 3. Resolver la semilla: si no se proporcionó, generar una a partir del
    # timestamp actual. Marcamos el origen para informar al usuario.
    semilla_autogenerada = args.seed is None
    if semilla_autogenerada:
        args.seed = int(time.time())

    # 4. Generar y escribir los N modelos
    print(f"Generando {args.n_models} modelos de {args.input.name}...")
    if semilla_autogenerada:
        print(f"  Semilla base: {args.seed}  (autogenerada — apúntala si quieres reproducir)")
    else:
        print(f"  Semilla base: {args.seed}")
    print(f"  Carpeta de salida: {args.output_dir}")
    if args.adaptacion:
        print(f"  Adaptación: {args.adaptacion}")
    print(f"  Modo: {args.modo}")
    print()

    # Resolver prefijo: por defecto, el nombre del fichero de entrada sin extensión.
    prefix = args.prefix if args.prefix else args.input.stem

    examen_base = examen_original
    if args.adaptacion:
        es_cognitiva = args.adaptacion in ("tdah", "dificultad_cognitiva")
        if es_cognitiva:
            print("  Aplicando reformulación de enunciados (puede tardar unos segundos si usa un LLM)...")
        examen_base = ADAPTACIONES[args.adaptacion](examen_original)
        if es_cognitiva:
            reformulados = 0
            simulados = 0
            for original, adaptada in zip(examen_original.preguntas, examen_base.preguntas):
                if adaptada.enunciado.startswith(PREFIJO_SIMULACION):
                    simulados += 1
                elif adaptada.enunciado != original.enunciado:
                    reformulados += 1
            partes = []
            if reformulados:
                partes.append(f"{reformulados} con LLM real")
            if simulados:
                partes.append(f"{simulados} en modo simulación")
            if partes:
                print(f"  Reformulación de enunciados: {', '.join(partes)}.")
                if simulados:
                    print("  (Simulación = no se encontró GROQ_API_KEY/GEMINI_API_KEY o la llamada falló; esos enunciados NO se reformularon y van marcados con [adaptado-simulado].)")
            else:
                print("  Reformulación de enunciados: ninguno superó el umbral de longitud; sin cambios.")
        print()

    archivos_generados: list[str] = []
    for i in range(args.n_models):
        semilla_modelo = args.seed + i
        modelo = barajar(examen_base, seed=semilla_modelo)

        modos_a_generar = ["profesor", "alumno"] if args.modo == "ambas" else [args.modo]

        for modo in modos_a_generar:
            modelo_modo = aplicar_modo(modelo, modo)
            sufijo_adaptacion = f"_{args.adaptacion}" if args.adaptacion else ""
            sufijo_modo = f"_{modo}" if (args.modo == "ambas" or modo == "alumno") else ""
            nombre_archivo = f"{prefix}_{i}_seed{semilla_modelo}{sufijo_adaptacion}{sufijo_modo}.tex"
            ruta_salida = args.output_dir / nombre_archivo
            ruta_salida.write_text(modelo_modo.to_latex(), encoding="utf-8")
            archivos_generados.append(nombre_archivo)
            print(f"  {nombre_archivo} (seed={semilla_modelo}, modo={modo})")

    try:
        historial = _registrar_ejecucion(
            output_dir=args.output_dir,
            input_path=args.input,
            seed=args.seed,
            n_models=args.n_models,
            adaptacion=args.adaptacion,
            modo=args.modo,
            archivos_generados=archivos_generados,
        )
        historial_msg = f"Historial actualizado: {historial}"
    except (PermissionError, OSError) as e:
        # Común en Windows si Excel/otro proceso tiene el _historial.csv abierto.
        # No es crítico: los .tex ya están escritos. Avisamos pero devolvemos 0.
        historial_msg = (
            f"Aviso: no se pudo actualizar el historial ({type(e).__name__}: {e}). "
            "Los ficheros .tex se han generado correctamente; ciérralo en Excel u "
            "otra aplicación y vuelve a ejecutar para actualizarlo."
        )

    print()
    print(f"Listo. {len(archivos_generados)} archivos escritos en {args.output_dir}.")
    print(f"Para regenerar este examen exactamente igual, ejecuta con --seed {args.seed}.")
    print(historial_msg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
