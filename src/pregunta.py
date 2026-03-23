import random
class Pregunta:
    def __init__(self, enunciado, opciones):
        self.enunciado = enunciado
        self.opciones = opciones

    def get_opciones_random(self):
        opciones_shuffle = self.opciones[:]
        random.shuffle(opciones_shuffle)
        return opciones_shuffle

    def to_latex(self):
        resultado = "\\begin{pregunta}\n"
        resultado += self.enunciado.strip() + "\n\n"
        resultado += "\\begin{enumerate}[label=(\\alph*)]\n"
        for opcion in self.get_opciones_random():
            resultado += "\\item " + opcion.strip() + "\n"
        resultado += "\\end{enumerate}\n"
        resultado += "\\end{pregunta}\n\n"
        return resultado