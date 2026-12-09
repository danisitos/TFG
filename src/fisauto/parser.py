from pathlib import Path
from fisauto.examen import Examen
from fisauto.pregunta import Pregunta
from fisauto.opcion import Opcion


def _extraer_grupo_llaves(texto: str, inicio: int) -> tuple[str, int]:

    if texto[inicio] != "{":
        raise ValueError("La posición de inicio no apunta a una llave de apertura '{', revisa el código")

    profundidad = 1
    pos = inicio + 1
    while pos < len(texto):
        if texto[pos] == "{":
            profundidad += 1
        elif texto[pos] == "}":
            profundidad -= 1
            if profundidad == 0:
                contenido = texto[inicio + 1:pos]
                return contenido, pos + 1
        pos += 1

    raise ValueError("Llaves desbalanceadas: no se encontró la llave de cierre correspondiente")

def _extraer_opcion(texto: str) -> Opcion:
    
    texto = texto.strip()
    
    marca = r"\correcta{"
    idx = texto.find(marca)
    if idx == -1:
        return Opcion(contenido=texto, es_correcta=False)
    
    inicio = idx + len(marca)
    
    # Contar llaves para encontrar el } que cierra
    profundidad = 1
    pos = inicio
    while pos < len(texto):
        if texto[pos] == "{":
            profundidad += 1
        elif texto[pos] == "}":
            profundidad -= 1
            if profundidad == 0:
                # Esta } cierra el \correcta{
                contenido = texto[inicio:pos]
                return Opcion(contenido=contenido.strip(), es_correcta=True)
        pos += 1
    
    raise ValueError(r"\correcta{...} sin cerrar correctamente (llaves desbalanceadas)")

def _parsear_pregunta(trozo : str) -> Pregunta:
    trozo = trozo.lstrip()
    if trozo.startswith("["):
        fin = trozo.find("]")
        if fin == -1:
            raise ValueError(r"Corchete '[' abierto sin cerrar en una pregunta")
        contenido_needspace = trozo[1:fin]
        if contenido_needspace.isdigit():
            needspace = int(contenido_needspace)
            trozo = trozo[fin + 1:]
        else:
            needspace = 10
    else:
        needspace = 10
    
    idx_lista = trozo.find(r"\begin{enumerate}")
    idx_grid = trozo.find(r"\opcionesGrid")
    if idx_lista == -1 and idx_grid == -1:
        raise ValueError(r"La pregunta no tiene bloque de opciones (ni \begin{enumerate} ni \opcionesGrid)")
    if idx_lista != -1 and idx_grid != -1:
        raise ValueError(r"La pregunta tiene a la vez \begin{enumerate} y \opcionesGrid; usa solo uno")
    if idx_grid != -1 and idx_lista == -1:
        # tiene "\opcionesGrid"
        resto = trozo[idx_grid + len(r"\opcionesGrid"):]
        pos = 0

        grupos = []
        for _ in range(5):
            while pos < len(resto) and resto[pos] != "{":
                pos += 1
            if pos >= len(resto):
                raise ValueError(r"\opcionesGrid debe tener 5 grupos (ancho + 4 opciones)")
            contenido, pos = _extraer_grupo_llaves(resto, pos)
            grupos.append(contenido)

        grid_ancho = grupos[0]
        opciones = [_extraer_opcion(c) for c in grupos[1:]]

        return Pregunta(
            enunciado=trozo[:idx_grid].strip(),
            opciones=opciones,
            needspace=needspace,
            formato="grid",
            grid_ancho=grid_ancho,
        )

    else: 
        # tiene "\begin{enumerate}"
        resto = trozo[idx_lista:]
        idx_fin = resto.find(r"\end{enumerate}")
        if idx_fin == -1:
            raise ValueError(r"Bloque \begin{enumerate} sin cerrar")
        bloque_opciones = resto[:idx_fin]
        trozos_items = bloque_opciones.split(r"\item")
        trozos_items = trozos_items[1:]
        if len(trozos_items) < 2:
            raise ValueError("La pregunta lista tiene menos de 2 opciones")
        opciones = []
        for item in trozos_items:
            opciones.append(_extraer_opcion(item))
        
        return Pregunta(
            enunciado=trozo[:idx_lista].strip(),
            opciones=opciones,
            needspace=needspace,
            formato="lista",
        )




def parsear(ruta_tex: Path) -> Examen:
    content: str = ruta_tex.read_text(encoding="utf-8")

    # 1. Localizar las marcas estructurales del documento
    index1 = content.find(r"\begin{document}")
    index2 = content.find(r"\end{document}")
    if index1 == -1:
        raise ValueError(r"El archivo no contiene \begin{document}")
    if index2 == -1:
        raise ValueError(r"El archivo no contiene \end{document}")

    # 2. Extraer lo que hay entre \begin{document} y \end{document}
    inicio_cuerpo = index1 + len(r"\begin{document}")
    cuerpo = content[inicio_cuerpo:index2]

    # 3. Partir el cuerpo por \pregunta. El primer trozo es el preludio (cabecera + instrucciones + \begin{enumerate} exterior), los demás son preguntas.
    trozos_raw = cuerpo.split(r"\pregunta")
    if len(trozos_raw) < 2:
        raise ValueError(r"El archivo no contiene preguntas")
    pre_cuerpo = trozos_raw[0]
    trozos_pregunta = trozos_raw[1:]

    # 4. Parsear cada trozo de pregunta a un objeto Pregunta
    preguntas = [_parsear_pregunta(t) for t in trozos_pregunta]

    for numero, pregunta in enumerate(preguntas, start=1):
        if not pregunta.enunciado.strip():
            raise ValueError(f"La pregunta {numero} no tiene enunciado")
        correctas = sum(1 for o in pregunta.opciones if o.es_correcta)
        if correctas == 0:
            raise ValueError(f"La pregunta {numero} no tiene ninguna opción correcta")
        if correctas > 1:
            raise ValueError(f"La pregunta {numero} tiene {correctas} opciones correctas (debe haber exactamente una)")

    # 5. Reconstruir las partes opacas que el Examen guardará tal cual.
    preambulo = content[:inicio_cuerpo] + pre_cuerpo
    # El cierre incluye el \end{enumerate} del entorno exterior + \end{document} + cola.
    cierre = "\n" + r"\end{enumerate}" + "\n" + content[index2:]
    return Examen(
        preambulo=preambulo,
        preguntas=preguntas,
        cierre=cierre,
    )
