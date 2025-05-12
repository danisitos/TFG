import random

class BancoPreguntas:
    def __init__(self):
        self.preguntas = []

    def agregar_pregunta(self, pregunta):
        self.preguntas.append(pregunta)

    def get_preguntas_random(self):
        preguntas_shuffle = self.preguntas[:]
        random.shuffle(preguntas_shuffle)
        return preguntas_shuffle