import random
from dataclasses import replace

from fisauto import examen
from fisauto.examen import Examen
from fisauto.pregunta import Pregunta


def barajar(examen: Examen, seed: int) -> Examen:
    rng = random.Random(seed)

    preguntas_con_opciones_barajadas = []
    for p in examen.preguntas:
        opciones_barajadas = rng.sample(p.opciones, k=len(p.opciones))
        pregunta_nueva = replace(p, opciones=opciones_barajadas)
        preguntas_con_opciones_barajadas.append(pregunta_nueva)

    preguntas_finales = rng.sample(
        preguntas_con_opciones_barajadas,
        k=len(preguntas_con_opciones_barajadas),
    )

    return replace(examen, preguntas=preguntas_finales)
