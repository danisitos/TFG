import re
from pregunta import Pregunta
from banco import BancoPreguntas
import sys

def extraer_preguntas_pregunta_env(tex_texto):
    banco = BancoPreguntas()
    bloques = re.findall(r'\\begin{pregunta}(.*?)\\end{pregunta}', tex_texto, re.DOTALL)

    for bloque in bloques:
        partes = re.split(r'\\begin{enumerate}\[label=\(\\alph\*\)\]', bloque, maxsplit=1)
        enunciado = partes[0].strip()
        opciones_raw = partes[1] if len(partes) > 1 else ''

        opciones = re.findall(r'\\item\s+(.*?)(?=\\item|\\end{enumerate})', opciones_raw, re.DOTALL)

        pregunta = Pregunta(enunciado, opciones)
        banco.agregar_pregunta(pregunta)

    return banco

def procesar_documento_pregunta_env(original_file, output_file):
    with open(original_file, 'r', encoding='utf-8') as f:
        contenido = f.read()

    # Separar en bloques: antes, preguntas, después
    bloques = re.split(r'(\\begin{pregunta}.*?\\end{pregunta})', contenido, flags=re.DOTALL)

    if len(bloques) < 3:
        print("⚠️ No se detectaron preguntas. No se ha modificado el documento.")
        return

    # Extraer solo los bloques de preguntas
    preguntas_texto = ''.join([b for i, b in enumerate(bloques) if i % 2 == 1])
    banco = extraer_preguntas_pregunta_env(preguntas_texto)

    # Generar nuevo bloque de preguntas
    nuevo_bloque = ''
    for pregunta in banco.get_preguntas_random():
        nuevo_bloque += pregunta.to_latex()

    # Reconstruir documento
    contenido_final = ''
    for i, bloque in enumerate(bloques):
        if i % 2 == 1:
            if i == 1:
                contenido_final += nuevo_bloque  # Solo en primer bloque de preguntas
        else:
            contenido_final += bloque

    # ✅ Limpiar líneas en blanco excesivas (más de 2)
    contenido_final = re.sub(r'\n{3,}', '\n\n', contenido_final)

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(contenido_final)

    print(f'✅ Documento randomizado generado en: {output_file}')

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Uso: python script.py <archivo_original> <archivo_salida>")
        sys.exit(1)

# archivo_original = "mainFIS3.tex"
# archivo_salida = "mainFIS3_randomizado.tex"
    archivo_original = sys.argv[1]
    archivo_salida = sys.argv[2]

    procesar_documento_pregunta_env(archivo_original, archivo_salida)
