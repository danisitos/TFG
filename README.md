# fisauto

**Generador automático de modelos aleatorios de examen tipo test a partir de un archivo LaTeX**, con soporte para adaptaciones a necesidades especiales (baja visión, dislexia, TDAH y dificultades cognitivas).

Trabajo Fin de Grado — Ingeniería del Software, UPM.

---

## Características

- Lee un archivo `.tex` con un examen tipo test y genera **N versiones distintas** con preguntas y opciones reordenadas.
- **Reproducible**: dada la misma entrada y semilla, los modelos generados son idénticos byte a byte.
- **Robusto**: el parser preserva inalterado el preámbulo y la cabecera LaTeX, por lo que el sistema es compatible con cualquier plantilla bien formada.
- **Cuatro adaptaciones a necesidades especiales**:
  - **Baja visión**: tipografía mayor, mayor interlineado, sans-serif.
  - **Dislexia**: tipografía sans-serif, mayor espaciado, alineación a la izquierda.
  - **TDAH**: intervenciones tipográficas + reformulación de enunciados largos vía LLM.
  - **Dificultad cognitiva**: tipografía adaptada + simplificación de vocabulario vía LLM.
- **Multi-proveedor LLM**: soporta Groq (gratuito, 30 RPM) y Google Gemini, con caída elegante a modo simulación si no hay clave configurada.
- **Validación anti-alucinación** mediante similitud léxica con reintentos automáticos.

---

## Requisitos

- Python 3.10 o superior
- pip
- (Opcional) LaTeX (`pdflatex`, `xelatex` o equivalente) para compilar los `.tex` generados a PDF.

---

## Instalación

```bash
# 1. Clonar el repositorio
git clone https://github.com/danisitos/TFG.git
cd TFG

# 2. Crear y activar un entorno virtual
python -m venv .venv

# En Windows (PowerShell):
.venv\Scripts\Activate.ps1
# En Linux/Mac:
source .venv/bin/activate

# 3. Instalar el proyecto en modo editable
pip install -e .

# 4. (Opcional) Instalar las dependencias del modo LLM real:
pip install -e ".[llm]"

# 5. (Opcional) Instalar las dependencias de desarrollo (tests, formato):
pip install -e ".[dev]"
```

---

## Uso básico

Genera 4 modelos aleatorios del examen de ejemplo:

```bash
python -m fisauto --input examples/main.tex --output-dir out --n-models 4 --seed 42
```

Esto crea en la carpeta `out/`:
- `modelo_0_seed42.tex`
- `modelo_1_seed43.tex`
- `modelo_2_seed44.tex`
- `modelo_3_seed45.tex`

Cada uno con las preguntas y opciones reordenadas de forma reproducible.

### Generar con adaptación

```bash
# Adaptación para baja visión
python -m fisauto --input examples/main.tex --output-dir out --n-models 2 --adaptacion baja_vision

# Adaptación para dislexia
python -m fisauto --input examples/main.tex --output-dir out --n-models 2 --adaptacion dislexia

# Adaptación para TDAH (requiere clave LLM o entrará en modo simulación)
python -m fisauto --input examples/main.tex --output-dir out --n-models 2 --adaptacion tdah

# Adaptación para dificultades cognitivas (requiere clave LLM o modo simulación)
python -m fisauto --input examples/main.tex --output-dir out --n-models 2 --adaptacion dificultad_cognitiva
```

### Historial automático de ejecuciones

Cada ejecución registra una línea en `out/_historial.csv` con todos los parámetros usados (fecha, archivo de entrada, semilla, número de modelos, adaptación, modo, archivos generados). Esto permite **trazabilidad completa** sin tener que apuntar nada manualmente: puedes abrir el CSV en Excel/Sheets, filtrar y recuperar cualquier ejecución pasada para regenerarla con `--seed <valor>`.

### Generar versiones para profesor y alumno

```bash
# Solo versión del profesor (correcta en negrita)
python -m fisauto --input examples/main.tex --output-dir out --n-models 2 --modo profesor

# Solo versión del alumno (correcta indistinguible)
python -m fisauto --input examples/main.tex --output-dir out --n-models 2 --modo alumno

# AMBAS versiones a la vez: por cada modelo se generan dos archivos
# (modelo_N_seedX_profesor.tex y modelo_N_seedX_alumno.tex)
python -m fisauto --input examples/main.tex --output-dir out --n-models 2 --modo ambas
```

El flag `--modo` es compatible con `--adaptacion`:

```bash
# Modelo adaptado a dislexia, versiones para profesor y alumno
python -m fisauto --input examples/main.tex --n-models 4 --seed 42 --adaptacion dislexia --modo ambas
```

### Compilar los modelos generados a PDF

```bash
cd out
pdflatex modelo_0_seed42.tex
# o, si tu .tex tiene imágenes y tipografías especiales:
xelatex modelo_0_seed42.tex
```

---

## Todas las opciones de la CLI

| Opción | Descripción | Por defecto |
|---|---|---|
| `--input` | Ruta al archivo `.tex` de entrada | (obligatorio) |
| `--output-dir` | Carpeta de salida (se crea si no existe) | `out` |
| `--n-models` | Número de modelos a generar | `4` |
| `--seed` | Semilla base. Cada modelo `i` usa `seed + i`. Si se omite, se autogenera a partir del timestamp y se muestra al final para que se pueda apuntar | autogenerada |
| `--prefix` | Prefijo del nombre de archivo de cada modelo | `modelo` |
| `--adaptacion` | Una de: `baja_vision`, `dislexia`, `tdah`, `dificultad_cognitiva` | (sin adaptación) |
| `--modo` | Modo de renderizado de la opción correcta: `profesor` (en negrita), `alumno` (indistinguible) o `ambas` (genera los dos archivos) | `profesor` |

---

## Modo LLM real (opcional)

Las adaptaciones `tdah` y `dificultad_cognitiva` usan un modelo de lenguaje para reformular los enunciados largos. **Sin clave de API configurada, el sistema funciona en modo simulación** y los enunciados afectados se marcan con el prefijo `[adaptado-simulado]`.

Para activar el modo real, configura **una** de las dos claves (Groq es la recomendada por su cuota gratuita generosa):

### Opción 1: Groq (recomendado)

1. Crear una clave gratuita en https://console.groq.com/keys (login con Google o GitHub).
2. Instalar la SDK: `pip install groq`.
3. Configurar la variable de entorno:

   - Windows (PowerShell):
     ```powershell
     setx GROQ_API_KEY "tu-clave-aqui"
     ```
     (Cerrar y reabrir PowerShell para que tome efecto.)
   - Linux/Mac:
     ```bash
     export GROQ_API_KEY="tu-clave-aqui"
     ```
     (Añadir a `~/.bashrc` o `~/.zshrc` para persistencia.)

### Opción 2: Google Gemini

1. Crear una clave en https://aistudio.google.com/apikey.
2. Instalar la SDK: `pip install google-genai`.
3. Configurar `GEMINI_API_KEY` igual que en el caso de Groq.

Si ambas claves están configuradas, el sistema usa Groq por defecto y Gemini como respaldo.

### Variable de depuración

Para ver mensajes detallados de la interacción con el LLM (alucinaciones detectadas, reintentos, etc.):

```bash
export FISAUTO_LLM_DEBUG=1   # Linux/Mac
$env:FISAUTO_LLM_DEBUG = "1"  # PowerShell
```

---

## Formato del archivo `.tex` de entrada

El sistema espera un `.tex` con tres macros definidas en el preámbulo:

```latex
% Comando para indicar la opción correcta (el parser lo detecta).
\newcommand{\correcta}[1]{\textbf{#1}}     % Modo profesor (la correcta en negrita)
% \newcommand{\correcta}[1]{#1}            % Modo alumno (indistinguible)

% Comando para cada pregunta (con argumento opcional para needspace).
\newcommand{\pregunta}[1][10]{\needspace{#1\baselineskip}\item}

% Comando para opciones en formato grid 2x2 (útil si las opciones son imágenes).
\newcommand{\opcionesGrid}[5]{...}
```

Y las preguntas deben estar envueltas en un `\begin{enumerate}...\end{enumerate}` exterior, dentro de `\begin{document}`:

```latex
\begin{document}
\begin{enumerate}[leftmargin=*]

\pregunta Enunciado de la pregunta 1
  \begin{enumerate}[label=\alph*)]
    \item Opción incorrecta
    \item \correcta{Opción correcta}
    \item Otra incorrecta
    \item Otra más
  \end{enumerate}

\pregunta[14] Enunciado de la pregunta 2 (con needspace=14)
  ...

\end{enumerate}
\end{document}
```

Ver `examples/main.tex` y `examples/main_matematicas.tex`, `main_python.tex`, `main_cultura.tex` para ejemplos completos.

---

## Tests

Ejecutar la suite completa:

```bash
pytest
```

Se incluyen tests unitarios y end-to-end de:
- Clases del dominio (`Opcion`, `Pregunta`, `Examen`).
- Función `barajar` (reproducibilidad, inmutabilidad, preservación de contenido).
- Parser (formato lista, formato grid, balanceo de llaves anidadas).
- CLI (flujo end-to-end con `.tex` de prueba).

---

## Estructura del proyecto

```
.
├── README.md                # Este archivo
├── pyproject.toml           # Configuración del paquete y dependencias
├── examples/                # .tex de ejemplo (UPM + 3 dominios extra)
│   ├── main.tex             # Examen real de Fundamentos de Ingeniería del Software
│   ├── main_matematicas.tex
│   ├── main_python.tex
│   └── main_cultura.tex
├── src/fisauto/             # Código fuente del paquete
│   ├── __init__.py
│   ├── __main__.py          # Punto de entrada para `python -m fisauto`
│   ├── cli.py               # Interfaz de línea de comandos
│   ├── parser.py            # Parser de .tex → Examen
│   ├── barajar.py           # Operación de aleatorización reproducible
│   ├── opcion.py            # Clase Opcion (dataclass frozen)
│   ├── pregunta.py          # Clase Pregunta (dataclass frozen)
│   ├── examen.py            # Clase Examen (dataclass frozen)
│   └── adaptaciones/        # Módulo de adaptaciones
│       ├── __init__.py
│       ├── baja_vision.py
│       ├── dislexia.py
│       ├── tdah.py
│       ├── dificultad_cognitiva.py
│       └── _llm_client.py   # Cliente LLM con multi-provider y graceful degradation
└── tests/                   # Tests con pytest
    ├── test_opcion.py
    ├── test_pregunta.py
    ├── test_examen.py
    ├── test_parser.py
    ├── test_barajar.py
    └── test_cli.py
```

---

## Arquitectura

El sistema se organiza en dos capas:

- **Capa de dominio** (`src/fisauto/`): entidades del problema (`Opcion`, `Pregunta`, `Examen`), parser y operaciones puras. No tiene conocimiento de argumentos CLI ni del sistema operativo.
- **Capa de aplicación** (`cli.py`): orquesta el flujo de uso (leer argumentos, cargar archivo, generar modelos, escribir resultados).

Principios de diseño aplicados:
- **Inmutabilidad** del dominio (dataclasses `frozen=True`) para garantizar reproducibilidad.
- **Funciones puras** (`barajar`, adaptaciones) que devuelven nuevas instancias en lugar de mutar.
- **Preservación de contexto opaco**: el parser modela únicamente lo que necesita manipular; el resto del documento (preámbulo, cabecera, paquetes) se preserva sin interpretar.
- **Graceful degradation** en el cliente LLM: ante cualquier fallo (clave ausente, red caída, cuota agotada), el sistema continúa con modo simulación en lugar de abortar.
- **Multi-provider** del LLM: estrategia de fallback automático entre proveedores.

---

## Limitaciones conocidas

- **Adaptación de imágenes a texto alternativo (alt-text):** no implementada. Las opciones que contienen imágenes no se describen textualmente para usuarios con baja visión severa. Considerado como trabajo futuro.
- **Alucinaciones ocasionales del LLM:** mitigadas con validación por similitud léxica + reintentos, pero no completamente eliminadas. En caso de fallo persistente, se devuelve el enunciado original.
- **El parser asume que el bloque de preguntas está envuelto en `\begin{enumerate}` exterior.** Otros entornos requerirían parametrización adicional.

---

## Autor

Daniel — Estudiante de Ingeniería del Software, UPM.

Tutor: Joaquín.
