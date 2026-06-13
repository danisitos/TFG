from pathlib import Path
from fisauto.examen import Examen
from fisauto.pregunta import Pregunta
from fisauto.opcion import Opcion


def _parsear_pregunta(trozo : str) -> Pregunta:
    trozo = trozo.lstrip()
    if trozo.startswith("["):
        fin= trozo.find("]")
        if fin == -1:
            raise ValueError(r"Corchete '[' abierto sin cerrar en una pregunta")
        contenido_needspace= trozo[1:fin]
        if contenido_needspace.isdigit():
            needspace= int(contenido_needspace)
            trozo= trozo[fin+1:]
        else:
            needspace= 10
    else:
        needspace= 10
    
    idx_lista = trozo.find(r"\begin{enumerate}")
    idx_grid = trozo.find(r"\opcionesGrid")
    if idx_lista == -1 and idx_grid == -1:
        raise ValueError(r"La pregunta no tiene bloque de opciones (ni \begin{enumerate} ni \opcionesGrid)")
    if idx_lista != -1 and idx_grid != -1:
        raise ValueError(r"La pregunta tiene a la vez \begin{enumerate} y \opcionesGrid; usa solo uno")
    if idx_grid!=-1 and idx_lista==-1:
        formato = "grid"
        enunciado= trozo[:idx_grid].strip()
        resto= trozo[idx_grid:]

    else:
        formato = "lista"
        enunciado= trozo[:idx_lista].strip()
        resto= trozo[idx_lista:]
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
            if item.find(r"\correcta") == -1:
                opciones.append(Opcion(contenido=item.strip(), es_correcta=False))
            else:
                opciones.append(Opcion(contenido=item.strip(), es_correcta=True))
    
        




        

    raise NotImplementedError("WIP _parsear_pregunta")




def parsear(ruta_tex: Path) -> Examen:
    content: str = ruta_tex.read_text(encoding="utf-8")
    index1 = content.find(r"\begin{document}")
    index2 = content.find(r"\end{document}")
    if index1==-1:
        raise ValueError(r"El archivo no contiene \begin{document}")
    if index2==-1:
        raise ValueError(r"El archivo no contiene \end{document}")

    inicio_cuerpo = index1 + len(r"\begin{document}")
    cuerpo= content[inicio_cuerpo: index2]
    trozos_raw: list = cuerpo.split(r"\pregunta") #.split suprime el separador \pregunta
    if len(trozos_raw)< 2:
        raise ValueError(r"El archivo no contiene preguntas")
        
    pre_cuerpo= trozos_raw[0]
    #para descartar el preludio que guardamos en precuerpo
    trozos_pregunta = trozos_raw[1:]

    



        
    raise NotImplementedError("WIP")