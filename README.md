# fisauto

**Generador automático de modelos aleatorios de examen tipo test a partir de un archivo LaTeX**, con soporte para adaptaciones a estudiantes con necesidades educativas especiales (baja visión, dislexia, TDAH y dificultades cognitivas).

Trabajo Fin de Grado en Ingeniería del Software — Escuela Técnica Superior de Ingeniería de Sistemas Informáticos (ETSISI), Universidad Politécnica de Madrid.

---

## Índice

1. [Qué hace fisauto](#qué-hace-fisauto)
2. [Requisitos](#requisitos)
3. [Instalación](#instalación)
4. [Uso básico](#uso-básico)
5. [Modo LLM real (opcional)](#modo-llm-real-opcional)
6. [Formato del archivo `.tex` de entrada](#formato-del-archivo-tex-de-entrada)
7. [Estructura del nombre de los ficheros generados](#estructura-del-nombre-de-los-ficheros-generados)
8. [Historial CSV](#historial-csv)
9. [Rendimiento y escalabilidad](#rendimiento-y-escalabilidad)
10. [Tests](#tests)
11. [Estructura del proyecto](#estructura-del-proyecto)
12. [Limitaciones y líneas futuras](#limitaciones-y-líneas-futuras)
13. [Autor y contexto](#autor-y-contexto)

---

## Qué hace fisauto

Fisauto es una herramienta de línea de comandos escrita en Python que actúa sobre un fichero LaTeX redactado por el docente y produce N versiones aleatorias del examen, con o sin adaptación a estudiantes con necesidades educativas especiales.

### Capacidades principales

- **Generación de N versiones distintas** con preguntas y opciones reordenadas. El coste marginal es de aproximadamente 6 milisegundos por versión: 1000 versiones se generan en menos de 6 segundos.
- **Reproducibilidad byte a byte** dada una semilla. Dos ejecuciones con la misma entrada y la misma semilla producen exactamente los mismos ficheros.
- **Cuatro adaptaciones a necesidades educativas especiales**:
  - `baja_vision`: tipografía mayor, mayor interlineado, sans-serif.
  - `dislexia`: fuente sans-serif, mayor espaciado, alineación a la izquierda sin justificar.
  - `tdah`: intervenciones tipográficas más reformulación de enunciados largos mediante un modelo de lenguaje.
  - `dificultad_cognitiva`: intervenciones tipográficas más simplificación semántica de enunciados largos mediante un modelo de lenguaje.
- **Modo profesor / alumno / ambas**: el modo `profesor` renderiza la opción correcta en negrita, `alumno` la deja indistinguible del resto, y `ambas` produce los dos ficheros por cada modelo en una sola ejecución.
- **Sufijo automático de adaptación en el nombre del fichero**: los ficheros generados incluyen el nombre de la adaptación en su nombre cuando corresponde, evitando que dos ejecuciones con la misma semilla pero distinta adaptación se pisen.
- **Prefijo automático por examen**: por defecto, el prefijo del nombre del fichero es el nombre del `.tex` de entrada sin extensión, de forma que dos ejecuciones sobre exámenes distintos con la misma semilla no colisionan en la misma carpeta de salida.
- **Marca visual adaptativa de la opción correcta en modo profesor**: si la opción correcta es texto se pone en negrita; si es una imagen (`\includegraphics{...}`) se enmarca con un recuadro fino, ya que las imágenes no pueden ir en negrita. Fisauto detecta el tipo de contenido automáticamente.
- **Cliente LLM multi-proveedor** (Groq y Google Gemini) con degradación elegante a modo simulación cuando no hay clave configurada.
- **Validación anti-alucinación**: cada reformulación LLM se compara con el enunciado original mediante similitud léxica (índice de Jaccard); si el modelo aluciña, se descarta y se reintenta; si tras N intentos sigue sin haber una reformulación válida, se conserva el enunciado original.
- **Historial CSV auditable** con todos los parámetros de cada ejecución.

### Cuándo tiene sentido usarlo

El caso de uso principal es una asignatura universitaria con alta demanda de matrícula (por ejemplo, Fundamentos de Ingeniería del Software, ETSISI, con más de 300 estudiantes por convocatoria) en la que el equipo docente necesita:

1. Repartir versiones distintas del examen a los estudiantes para reducir la copia.
2. Adaptar el examen a estudiantes con alguna de las cuatro necesidades especiales soportadas.
3. Producir simultáneamente la versión para el estudiante y la versión de corrección.
4. Regenerar cualquier examen histórico ante una reclamación o revisión.

En este escenario, el proceso manual del docente puede pasar de varias horas o días a varios segundos.

---

## Requisitos

- Python 3.10 o superior.
- pip.
- Un sistema operativo compatible (Windows 10 o superior, macOS 12 o superior, o cualquier distribución Linux moderna).
- (Opcional) LaTeX (`pdflatex`, `xelatex` o `lualatex`) para compilar los `.tex` generados a PDF.
- (Opcional) Una clave de API de un proveedor LLM (Groq o Google Gemini) para las adaptaciones cognitivas en modo real.

---

## Instalación

```bash
# 1. Obtener el código
git clone https://github.com/danisitos/TFG.git
cd TFG

# 2. Crear y activar un entorno virtual
python -m venv .venv

# En Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# En Linux o macOS:
source .venv/bin/activate

# 3. Instalar el proyecto en modo editable
pip install -e .

# 4. (Opcional) Instalar las dependencias del modo LLM real
pip install -e ".[llm]"

# 5. (Opcional) Instalar las dependencias de desarrollo (tests, formato)
pip install -e ".[dev]"
```

Verificación:

```bash
python -m fisauto --help
```

Si aparece la lista de opciones, la instalación es correcta.

---

## Uso básico

### Generar cuatro versiones sin adaptación

```bash
python -m fisauto --input examples/main.tex --output-dir out --n-models 4 --seed 42
```

Produce en la carpeta `out/`:

- `main_0_seed42.tex`
- `main_1_seed43.tex`
- `main_2_seed44.tex`
- `main_3_seed45.tex`

El prefijo del nombre de fichero es el nombre del `.tex` de entrada sin extensión (en el ejemplo, `main`). Este comportamiento evita que dos ejecuciones sobre exámenes distintos con la misma semilla produzcan ficheros con el mismo nombre. Si prefieres un prefijo distinto, pásalo con `--prefix TU_PREFIJO`.

Cada uno con las preguntas y opciones reordenadas de forma reproducible.

### Generar con adaptación

```bash
# Baja visión
python -m fisauto --input examples/main.tex --output-dir out --n-models 2 --adaptacion baja_vision

# Dislexia
python -m fisauto --input examples/main.tex --output-dir out --n-models 2 --adaptacion dislexia

# TDAH (usa LLM real si hay clave configurada, si no cae a modo simulación)
python -m fisauto --input examples/main.tex --output-dir out --n-models 2 --adaptacion tdah

# Dificultad cognitiva
python -m fisauto --input examples/main.tex --output-dir out --n-models 2 --adaptacion dificultad_cognitiva
```

Los ficheros generados incorporan automáticamente el nombre de la adaptación:

- `main_0_seed42_baja_vision.tex`
- `main_1_seed43_baja_vision.tex`
- etc.

Esto evita que dos ejecuciones con la misma semilla pero distinta adaptación se pisen mutuamente. Por ejemplo, la siguiente secuencia:

```bash
python -m fisauto --input examples/main.tex --output-dir out --seed 42 --n-models 2
python -m fisauto --input examples/main.tex --output-dir out --seed 42 --n-models 2 --adaptacion dislexia
```

deja en `out/` los cuatro ficheros: `main_0_seed42.tex`, `main_1_seed43.tex`, `main_0_seed42_dislexia.tex` y `main_1_seed43_dislexia.tex`, permitiendo comparar visualmente el efecto de la adaptación.

### Generar versiones profesor y alumno

```bash
# Solo versión profesor (por defecto)
python -m fisauto --input examples/main.tex --output-dir out --n-models 2 --modo profesor

# Solo versión alumno
python -m fisauto --input examples/main.tex --output-dir out --n-models 2 --modo alumno

# Ambas versiones a la vez (dos ficheros por modelo)
python -m fisauto --input examples/main.tex --output-dir out --n-models 2 --modo ambas
```

En modo `ambas`, cada modelo produce dos ficheros con sufijo `_profesor` y `_alumno` respectivamente. El modo `--modo` es combinable con `--adaptacion`:

```bash
# Modelo adaptado a dislexia, versiones profesor y alumno de cada uno
python -m fisauto --input examples/main.tex --n-models 4 --seed 42 --adaptacion dislexia --modo ambas
```

Genera ocho ficheros del tipo `[nombre_examen]_i_seedS_dislexia_profesor.tex` y `[nombre_examen]_i_seedS_dislexia_alumno.tex`.

### Compilar los modelos generados a PDF

Los ficheros generados son `.tex` válidos, listos para compilar con cualquier motor LaTeX:

```bash
cd out
pdflatex main_0_seed42.tex
# o, si el .tex tiene imágenes o tipografías especiales:
xelatex main_0_seed42.tex
```

Si el examen de entrada referencia imágenes externas (logos, diagramas), la carpeta con esas imágenes debe estar accesible desde la carpeta de salida. La solución más simple es copiar `examples/image/` junto a los `.tex` generados o compilar desde `examples/`.

### Todas las opciones de la CLI

| Opción | Descripción | Por defecto |
|---|---|---|
| `--input` | Ruta al archivo `.tex` de entrada | (obligatorio) |
| `--output-dir` | Carpeta de salida (se crea si no existe) | `out` |
| `--n-models` | Número de modelos a generar | `4` |
| `--seed` | Semilla base. La versión `i` se genera con `seed + i`. Si se omite se autogenera y se imprime en pantalla | autogenerada |
| `--prefix` | Prefijo del nombre de fichero de cada modelo | nombre del fichero de entrada sin extensión |
| `--adaptacion` | Una de: `baja_vision`, `dislexia`, `tdah`, `dificultad_cognitiva` | (sin adaptación) |
| `--modo` | `profesor` (correcta en negrita), `alumno` (indistinguible) o `ambas` | `profesor` |

---

## Modo LLM real (opcional)

Las adaptaciones `tdah` y `dificultad_cognitiva` invocan un modelo de lenguaje para reformular los enunciados largos. Sin clave de API configurada, el sistema opera en modo simulación y los enunciados afectados se marcan con el prefijo `[adaptado-simulado]`. Para activar el modo real, configura una de las dos claves siguientes.

### Opción 1: Groq (recomendada)

Groq ofrece un plan gratuito con 30 peticiones por minuto y 14.400 peticiones diarias, más que suficiente para el caso de uso típico.

1. Crear una clave gratuita en <https://console.groq.com/keys> (login con Google o GitHub).
2. Instalar el SDK:
   ```bash
   pip install groq
   ```
3. Configurar la variable de entorno:

   - Windows (PowerShell, permanente):
     ```powershell
     setx GROQ_API_KEY "tu-clave-aqui"
     ```
     Cerrar y reabrir PowerShell para que tome efecto.
   - Linux o macOS:
     ```bash
     echo 'export GROQ_API_KEY="tu-clave-aqui"' >> ~/.bashrc
     source ~/.bashrc
     ```

### Opción 2: Google Gemini

1. Crear una clave en <https://aistudio.google.com/apikey>.
2. Instalar el SDK:
   ```bash
   pip install google-genai
   ```
3. Configurar `GEMINI_API_KEY` del mismo modo que `GROQ_API_KEY`.

Si ambas claves están presentes, el sistema utiliza Groq de forma preferente y Gemini como respaldo automático.

### Depuración

Para ver mensajes detallados de la interacción con el LLM (alucinaciones detectadas, reintentos, fallos de red):

```bash
export FISAUTO_LLM_DEBUG=1        # Linux o macOS
$env:FISAUTO_LLM_DEBUG = "1"       # PowerShell
```

---

## Formato del archivo `.tex` de entrada

El sistema requiere que el `.tex` de entrada defina cuatro macros en el preámbulo:

```latex
% Marca la opción correcta cuando es TEXTO. Fisauto la redefinirá según --modo.
\newcommand{\correcta}[1]{\textbf{#1}}

% Marca la opción correcta cuando es una IMAGEN (el docente no la usa directamente
% en el cuerpo del examen: solo la declara aquí y fisauto la aplica automáticamente
% al detectar \includegraphics en el contenido de la opción correcta).
\newcommand{\correctaImg}[1]{{\setlength{\fboxsep}{1pt}\fbox{#1}}}

% Marca cada pregunta. El argumento opcional N es el needspace en líneas.
\newcommand{\pregunta}[1][10]{\needspace{#1\baselineskip}\item}

% Opcional: rejilla 2x2 para preguntas con cuatro opciones en imagen.
\newcommand{\opcionesGrid}[5]{...}
```

Y las preguntas deben ir dentro de un `\begin{enumerate}...\end{enumerate}` exterior:

```latex
\begin{document}
\begin{enumerate}[leftmargin=*]

\pregunta ¿Cuál es el resultado de $2 + 2$?
  \begin{enumerate}[label=\alph*)]
    \item 3
    \item \correcta{4}
    \item 5
    \item 6
  \end{enumerate}

\pregunta[14] Enunciado más largo con needspace 14
  ...

\end{enumerate}
\end{document}
```

En la carpeta `examples/` se distribuyen dos plantillas de referencia listas para usar:

- `examples/plantilla_minima.tex`: plantilla autocontenida con las cuatro macros y dos preguntas de ejemplo. Compila sin imágenes externas y es la más adecuada para empezar un examen desde cero.
- `examples/main.tex`: examen real de Fundamentos de Ingeniería del Software con la cabecera institucional completa de la ETSISI (logos UPM y ETSISI, banda superior con fecha y duración, insignia de versión). Es la más adecuada para adaptar la cabecera institucional propia y ver los dos formatos de opciones (lista y rejilla 2×2).

Junto a ellas hay tres plantillas auxiliares (`main_matematicas.tex`, `main_python.tex`, `main_cultura.tex`) útiles como material adicional de prueba, tres ejemplos generados a modo de referencia (`main_0_seed42.tex`, `main_1_seed43.tex`, `main_2_seed44.tex`, producidos ejecutando fisauto sobre `main.tex` con semilla 42), y la carpeta `examples/image/` con los recursos gráficos referenciados desde `main.tex` (logos institucionales, imagen del bloque de instrucciones y diagramas de las preguntas).

---

## Estructura del nombre de los ficheros generados

Los ficheros generados por fisauto siguen el patrón siguiente:

```
{prefix}_{i}_seed{S}[_adaptacion][_modo].tex
```

donde:

- `{prefix}` es el valor del argumento `--prefix`. Si no se pasa, por defecto es el nombre del fichero de entrada sin extensión (por ejemplo, `main_cultura.tex` → prefijo `main_cultura`).
- `{i}` es el índice del modelo dentro de la ejecución, empezando en 0.
- `{S}` es la semilla concreta usada para esa versión (`seed` base más `i`).
- `_adaptacion` aparece únicamente si se pasó `--adaptacion`, y contiene el nombre de la adaptación (`baja_vision`, `dislexia`, `tdah` o `dificultad_cognitiva`).
- `_modo` aparece en la versión de alumno (tanto con `--modo alumno` como con `--modo ambas`) como `_alumno`, y en la de profesor (`_profesor`) únicamente con `--modo ambas`; en modo profesor individual se omite por ser el modelo base.

Ejemplos:

| Comando | Nombre generado |
|---|---|
| `--seed 42 --n-models 1` | `main_0_seed42.tex` |
| `--seed 42 --n-models 1 --adaptacion dislexia` | `main_0_seed42_dislexia.tex` |
| `--seed 42 --n-models 1 --modo alumno` | `main_0_seed42_alumno.tex` |
| `--seed 42 --n-models 1 --modo ambas` | `main_0_seed42_profesor.tex` y `main_0_seed42_alumno.tex` |
| `--seed 42 --n-models 1 --adaptacion tdah --modo ambas` | `main_0_seed42_tdah_profesor.tex` y `main_0_seed42_tdah_alumno.tex` |

Esta convención de nombres garantiza que ejecuciones con la misma semilla base pero distinta adaptación (o distinto modo) no se sobreescriban entre sí, y permite tener en una misma carpeta el conjunto completo de variantes del examen para comparar.

---

## Historial CSV

Cada ejecución añade una fila al fichero `_historial.csv` en la carpeta de salida con los parámetros completos:

```
fecha, archivo_entrada, semilla_base, n_modelos, adaptacion, modo, archivos_generados
```

Este historial es la fuente única de verdad para regenerar cualquier examen histórico. Basta abrir el CSV en Excel, LibreOffice Calc o Google Sheets, filtrar por fecha o por archivo de entrada, y ejecutar de nuevo el comando con la semilla correspondiente para obtener ficheros idénticos byte a byte.

**Aviso al usuario de Windows**: si tienes el `_historial.csv` abierto en Excel u otra aplicación con acceso exclusivo mientras ejecutas fisauto, la escritura del historial puede fallar. En ese caso, fisauto termina correctamente (los `.tex` se generan igual), avisa por pantalla del motivo y devuelve código 0 sin registrar la ejecución en el historial. Cierra Excel y vuelve a ejecutar si necesitas la entrada.

---

## Rendimiento y escalabilidad

El coste temporal de fisauto se ajusta al modelo lineal siguiente:

```
T(N) ≈ 0,09 s + N × 0,006 s
```

donde `N` es el número de versiones solicitadas. El término constante corresponde al arranque del intérprete Python y al parseo del fichero de entrada; el término lineal, al barajado y a la escritura en disco. Medidas empíricas realizadas sobre el examen de referencia:

| N | Tiempo medido |
|---|---|
| 4 | 0,109 s |
| 100 | 0,670 s |
| 300 | 1,790 s |
| 1000 | 5,830 s |

El error entre el modelo y las medidas es inferior al 5 % en todo el rango.

Cuando se activa una adaptación basada en LLM real, el término constante crece en 5-15 segundos correspondientes a la única llamada al proveedor por ejecución (independientemente de N), gracias a que la adaptación se aplica al examen base una sola vez antes del bucle de generación.

---

## Tests

Suite completa con pytest:

```bash
pytest -v
```

Ejecución selectiva por categoría:

```bash
pytest tests/caja_negra/    # tests sobre el contrato observable
pytest tests/caja_blanca/   # tests sobre el algoritmo interno
```

Los tests incluyen:

- Clases del dominio (`Opcion`, `Pregunta`, `Examen`).
- Operación `barajar`: reproducibilidad, inmutabilidad, preservación del conjunto de preguntas y respuestas correctas.
- Parser: formato lista, formato rejilla, balanceo de llaves anidadas, ficheros malformados.
- CLI end-to-end: BVT sobre `--n-models` y `--seed`, particiones de equivalencia sobre `--adaptacion` y `--modo`, combinaciones representativas, verificación de que los nombres de fichero incluyen el sufijo de adaptación.
- Cliente LLM: tokenización, similitud Jaccard, degradación a modo simulación, reintentos.
- Reproducibilidad: identidad byte a byte con misma semilla, invariancia del orden bajo distintas adaptaciones.

Cobertura global superior al 88 % (100 % en los módulos del dominio).

---

## Estructura del proyecto

```
.
├── README.md                       # Este archivo
├── pyproject.toml                  # Configuración del paquete y dependencias
├── .gitignore
├── examples/                       # Plantillas y exámenes de ejemplo
│   ├── plantilla_minima.tex        # Plantilla autocontenida (recomendada para empezar)
│   ├── main.tex                    # Examen real de FIS con cabecera ETSISI
│   ├── main_matematicas.tex
│   ├── main_python.tex
│   ├── main_cultura.tex
│   ├── main_0_seed42.tex            # Ejemplo generado (fisauto --input main.tex --seed 42)
│   ├── main_1_seed43.tex            # Ejemplo generado
│   ├── main_2_seed44.tex            # Ejemplo generado
│   └── image/                      # Logos y diagramas referenciados por main.tex
│       ├── logoescudoupm.png
│       ├── etsisilogo.png
│       ├── InstruccionesExamen.png
│       └── ... (diagramas del examen)
├── src/fisauto/                    # Código fuente del paquete
│   ├── __init__.py
│   ├── __main__.py                 # Punto de entrada para `python -m fisauto`
│   ├── cli.py                      # Interfaz de línea de comandos
│   ├── parser.py                   # Parser .tex -> Examen
│   ├── barajar.py                  # Aleatorización reproducible
│   ├── modo.py                     # Modos profesor / alumno
│   ├── opcion.py                   # Clase Opcion (frozen dataclass)
│   ├── pregunta.py                 # Clase Pregunta (frozen dataclass)
│   ├── examen.py                   # Clase Examen (frozen dataclass)
│   └── adaptaciones/
│       ├── __init__.py
│       ├── baja_vision.py
│       ├── dislexia.py
│       ├── tdah.py
│       ├── dificultad_cognitiva.py
│       └── _llm_client.py          # Cliente LLM multi-proveedor con degradación
└── tests/                          # Tests con pytest
    ├── caja_negra/                 # Tests sobre el contrato observable
    │   ├── test_adaptaciones.py
    │   ├── test_barajar.py
    │   ├── test_cli.py
    │   ├── test_examen.py
    │   ├── test_opcion.py
    │   ├── test_parser.py
    │   ├── test_pregunta.py
    │   └── test_reproducibilidad.py
    └── caja_blanca/                # Tests sobre el algoritmo interno
        ├── test_barajar_paths.py
        ├── test_llm_client.py
        ├── test_modo.py
        └── test_parser_internals.py
```

---

## Limitaciones y líneas futuras

### Limitaciones conocidas

- **Adaptación de imágenes a texto alternativo**: no implementada. Las opciones que contienen imágenes no se describen textualmente para estudiantes con ceguera severa. Su solución requiere modelos de lenguaje multimodales más una validación específica para que la descripción generada no revele la respuesta correcta.
- **Conservación estricta de la estructura sintáctica del enunciado**: el modelo de lenguaje puede en ocasiones transformar una interrogación en una afirmación al reformular. Estos casos pasan la validación por similitud léxica al compartir vocabulario, pero perderían el matiz pedagógico.
- **Dependencia de una convención LaTeX concreta**: el sistema exige el uso de cuatro macros (`\pregunta`, `\correcta`, `\correctaImg`, `\opcionesGrid`) y un `\begin{enumerate}` exterior. Otros entornos (como el paquete `exam`) requerirían adaptar el fichero de entrada.
- **Sobreescritura sin advertencia** cuando el nombre de fichero coincide entre dos ejecuciones. El sufijo automático de adaptación mitiga este problema para el caso más frecuente (ejecuciones con y sin adaptación sobre la misma semilla), pero no lo elimina por completo.

### Líneas futuras identificadas

- **Modo interactivo del CLI y variante web**: preguntar al docente el número de preguntas y de opciones y ir solicitándolas por prompts sucesivos, para generar automáticamente el `.tex` completo sin que el docente necesite conocer LaTeX.
- **Flag `--no-overwrite` o modo `--archive`**: para casos residuales de conflicto en el nombre de fichero.
- **Internacionalización**: catálogo de mensajes y prompts LLM en varios idiomas.
- **Exportación a formatos LMS**: exportador adicional a GIFT (Moodle), QTI y XML compatible con las principales plataformas.
- **Panel visual de comparación de versiones**: subcomando o interfaz web para comparar dos versiones del mismo examen lado a lado y auditar la aleatorización sin compilar los PDF.
- **Soporte para LLMs locales** (Ollama, LM Studio) como proveedor adicional para escenarios sensibles a la privacidad.
- **Descripción automática de imágenes con modelos multimodales** para resolver la limitación de accesibilidad más importante del sistema.

---

## Autor y contexto

- Autor: Daniel Jiménez Álvarez.
- Tutor: Joaquín Gayoso Cabada.
- Titulación: Grado en Ingeniería del Software, ETSISI, Universidad Politécnica de Madrid.
- Curso académico: 2025-2026.

El caso de estudio principal del proyecto es la asignatura Fundamentos de Ingeniería del Software (FIS), cuyo equipo docente ha proporcionado el examen real de referencia utilizado durante el desarrollo y la validación del sistema.
