# Decisiones de diseño — Parser, Examen y barajado

> Sesión del 2026-05-21. Resumen de las decisiones acordadas antes de
> implementar el parser y la clase `Examen`. Servirá como guía para
> el código y como material directo para la memoria del TFG.

---

## 1. Lo que ya está hecho

- `src/fisauto/opcion.py` — `Opcion(contenido: str, es_correcta: bool)`, con `to_latex()` que envuelve en `\correcta{...}` si `es_correcta=True`.
- `src/fisauto/pregunta.py` — `Pregunta(enunciado, opciones, needspace=10, formato="lista", grid_ancho="0.38\\textwidth")`. `to_latex()` es **puro**: serializa el orden actual, no baraja por dentro.
- 5 tests pasando con pytest (2 de `Opcion` + 3 de `Pregunta`).
- Decisión transversal de **agnosticismo de contenido**: ni `Opcion` ni `Pregunta` interpretan el LaTeX que llevan dentro; lo guardan como texto opaco. Eso les permite contener imágenes, comandos personalizados o cualquier macro sin tener que entenderlo.

---

## 2. Estructura del .tex de entrada

El archivo `examples/main.tex` se divide conceptualmente en tres zonas:

1. **Preámbulo (en sentido amplio)**: todo lo que hay desde el principio del archivo hasta justo antes del primer `\pregunta`. Incluye `\documentclass`, los `\usepackage`, las definiciones (`\newcommand` para `\correcta`, `\pregunta`, `\opcionesGrid`), `\begin{document}`, la cabecera con `\ExamHeader`, las instrucciones azules con `\uline`, y el `\begin{enumerate}[leftmargin=*]` exterior.
2. **Bloque de preguntas**: una secuencia de `\pregunta[N]?` (con o sin needspace), cada una seguida de su enunciado y de su bloque de opciones (formato `\begin{enumerate}` o formato `\opcionesGrid`).
3. **Cierre**: `\end{enumerate}` (del exterior) + `\end{document}` + posibles líneas en blanco al final.

**Nomenclatura adoptada** en el código: la zona 1 se llama `preambulo` (cómodo pero técnicamente impreciso — el preámbulo LaTeX estricto acaba en `\begin{document}`; aclarar este matiz en la memoria con una nota).

---

## 3. Clase `Examen`

El parser **no devuelve `list[Pregunta]`**, devuelve un `Examen` con tres atributos:

```python
@dataclass(frozen=True)
class Examen:
    preambulo: str
    preguntas: list[Pregunta]
    cierre: str
```

- `preambulo` y `cierre` se guardan como **strings opacos**. El programa no los entiende, solo los copia. Eso le permite ser compatible con cualquier template LaTeX bien formado.
- `preguntas` es lo único que el dominio modela de verdad.
- `frozen=True` (inmutabilidad) impide modificaciones accidentales: las operaciones que "cambian" un examen en realidad devuelven uno nuevo.

`Examen.to_latex()` es composición pura:

> Devuelve `preambulo + "\n".join(p.to_latex() for p in preguntas) + cierre`.

Cada capa renderiza la suya: `Examen` orquesta, `Pregunta` se renderiza a sí misma, `Opcion` se renderiza a sí misma. **Principio de responsabilidad única.**

---

## 4. Parser — estrategia

Estrategia adoptada: **dos pasadas separadas — segmentar primero, clasificar después**.

Pasos de alto nivel:

1. Leer el archivo entero como string.
2. Localizar `\begin{document}` y `\end{document}`. Quedarse con lo que hay en medio.
3. Hacer `split` por `\pregunta`. El primer trozo del split **no es una pregunta** (es cabecera + instrucciones + `\begin{enumerate}` exterior) → descartar.
4. Para cada trozo restante: pasarlo a una función de parseo individual que devuelva un `Pregunta`.
5. Lo que sobra (lo descartado de la zona 1 + lo descartado del trozo final) se guarda como `preambulo` y `cierre` del `Examen`.

### Detección del tipo de pregunta (dentro del parseo individual)

- ¿Aparece `\begin{enumerate}` dentro del trozo? → `formato = "lista"`. Las opciones son los `\item`. La pregunta acaba en su `\end{enumerate}`.
- ¿Aparece `\opcionesGrid{ancho}` dentro del trozo? → `formato = "grid"`. Las opciones son los siguientes 4 grupos entre llaves. Capturar también `ancho` en `grid_ancho`.
- ¿Hay `[N]` justo después de `\pregunta`? → extraer `needspace = N`. Si no, dejar el default.

### Detección de la opción correcta

- Una opción está marcada como correcta si su contenido aparece envuelto en `\correcta{...}`. Al parsear, se desenvuelve y se guarda como `Opcion(contenido=..., es_correcta=True)`.
- Compatibilidad opcional: si en lugar de `\correcta{...}` aparece `\textbf{...}` (formato antiguo), emitir un warning con el número de pregunta y tratarlo como correcta.

### Robustez

- **No confiar en la indentación** para distinguir el `\end{enumerate}` exterior del interior. La indentación es cosmética en LaTeX y puede cambiar entre editores. Las señales válidas son estructurales (posición relativa, profundidad, o el corte por `\begin{document}` / `\end{document}`).
- **Advertir si aparece `\pregunta` en contextos sospechosos** (dentro de un enunciado, p.ej. citado literal). Es muy improbable, pero un warning con número de línea protege al usuario.
- **Preservar texto opaco entre preguntas**. El parser antiguo (`src_old/`) tenía un bug por el que perdía lo que hubiera entre el `\end{enumerate}` de una pregunta y el `\pregunta` siguiente. Aquí no debe pasar.

---

## 5. Operación `barajar`

Firma:

```python
def barajar(examen: Examen, seed: int) -> Examen
```

Contrato:

- **No muta** el `examen` recibido. Devuelve un `Examen` nuevo.
- El examen devuelto tiene el **mismo `preambulo` y el mismo `cierre`** (literalmente los mismos strings, sin copiar).
- El examen devuelto tiene el **mismo multiconjunto de preguntas**, pero en otro orden.
- Dentro de cada pregunta, el multiconjunto de opciones es el mismo, pero en otro orden.
- Dado el mismo `examen` y la misma `seed`, devuelve siempre el mismo resultado (función pura).

Implementación de alto nivel:

1. Crear un generador local: `rng = random.Random(seed)`. **Nunca tocar `random.seed(...)` global.**
2. Por cada pregunta del examen original, crear una pregunta nueva con `opciones` reordenadas usando `rng.sample(p.opciones, k=len(p.opciones))`. (Usar `sample`, no `shuffle`, para no mutar la lista original.)
3. Crear la lista final de preguntas reordenadas con `rng.sample(nuevas_preguntas, k=len(nuevas_preguntas))`.
4. Devolver `Examen(preambulo=examen.preambulo, preguntas=nueva_lista, cierre=examen.cierre)`.

Como `Examen` y `Pregunta` están declaradas con `@dataclass(frozen=True)`, la herramienta natural para crear copias modificadas es `dataclasses.replace(...)`.

---

## 6. Reproducibilidad y semilla

- La aleatoriedad en Python es **pseudoaleatoria**: dada una semilla, la secuencia generada es determinista. Eso permite **regenerar exactamente los mismos modelos** en cualquier momento futuro.
- La CLI expondrá `--seed N`. Cada modelo `i` se baraja con sub-semilla `seed + i`. Eso garantiza que:
  - Modelos distintos entre sí dentro de la misma ejecución.
  - La misma semilla base produce **byte a byte** los mismos modelos cuando se relanza.
- Anotar la semilla usada para cada examen real es defendible y auditable: queda en logs, en el nombre del archivo, o como parte de los metadatos del modelo generado.
- Esto se vende en la memoria bajo el epígrafe **"reproducibilidad y trazabilidad de los modelos generados"**.

---

## 7. Capa de aplicación vs capa de dominio

| Capa | Qué sabe | Qué NO sabe | Ubicación |
|------|----------|-------------|-----------|
| **Dominio** | Qué es un examen, una pregunta, una opción; cómo se barajan; cómo se renderizan a LaTeX | Argumentos de línea de comandos, archivos, web, Flask, stdout | `src/fisauto/` |
| **Aplicación** | Cómo se leen los argumentos, cómo se carga un archivo, dónde se escribe, cómo se loguea | Nada del dominio que no esté expuesto por sus métodos | `src/fisauto/cli.py` (pronto), `src/fisauto/web.py` (más adelante) |

- La capa de dominio es **testeable sin disco**.
- La capa de aplicación es **intercambiable** (CLI y Web comparten el mismo dominio).
- Esta separación se llama **arquitectura por capas** (también: **arquitectura hexagonal** si se generaliza con puertos/adaptadores). Es defendible en la memoria.

---

## 8. Flujo end-to-end (pseudocódigo de alto nivel)

```
# Capa de aplicación (cli.py)
examen_original = parsear(ruta_tex)

for i in range(n_modelos):
    modelo_i = barajar(examen_original, seed + i)
    escribir(carpeta_out / f"modelo_{i}.tex", modelo_i.to_latex())
```

`examen_original` no cambia nunca. Cada `modelo_i` es un examen nuevo, derivado de él con una semilla concreta y reproducible.

---

## 9. Vocabulario para la memoria

Conceptos clave que ya están justificados y se pueden usar en los capítulos de análisis y diseño:

- **Inmutabilidad / funciones puras** → reproducibilidad y testabilidad.
- **Preservación de contexto opaco / template + payload** → robustez del parser frente a cualquier preámbulo LaTeX válido.
- **Separación dominio/aplicación (arquitectura por capas)** → intercambiabilidad CLI ↔ Web.
- **Principio de responsabilidad única (SRP)** → cada clase renderiza solo su parte.
- **Reproducibilidad y trazabilidad** → cada modelo es regenerable a partir de su semilla.
- **Clase de equivalencia** → todos los modelos generados son equivalentes en contenido y se diferencian solo en presentación; eso es testeable.

---

## 10. Siguiente paso de código

Implementar el parser en `src/fisauto/parser.py` siguiendo los pasos 1-5 de la sección 4. Test mínimo: parsear `examples/main.tex` y comprobar que devuelve un `Examen` con 15 preguntas en el orden correcto, con la opción correcta marcada en cada una. Tests de regresión por tipo de pregunta (lista normal, lista con foto en enunciado, grid).
