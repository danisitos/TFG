import re
import glob
import os

def generarSinNegrita(archivo):
    print(f"Procesando {archivo}...")

    with open(archivo, "r", encoding="utf-8") as f:
        contenido = f.read()

    # Quitar negritas solo dentro de los ítems
    def quitar_negrita_en_item(match):
        texto_item = match.group(1)
        texto_limpio = re.sub(r'\\textbf\{(.*?)\}', r'\1', texto_item, flags=re.DOTALL)
        return "\\item " + texto_limpio

    nuevo_contenido = re.sub(
        r'\\item\s*(.*?)(?=(\\item|\\end\{enumerate\}))',
        lambda m: quitar_negrita_en_item(m),
        contenido,
        flags=re.DOTALL
    )

    # Crear copia con sufijo _clean.tex
    base, ext = os.path.splitext(archivo)
    archivo_salida = f"{base}_clean{ext}"

    with open(archivo_salida, "w", encoding="utf-8") as f:
        f.write(nuevo_contenido)

    print(f"Copia creada: {archivo_salida}")

print("Hecho.")

if __name__ == "__main__":
#    for archivo in glob.glob("Main[A-D].tex"):
#        generarSinNegrita(archivo)

#    generarSinNegrita("AlternativoF.tex")

    generarSinNegrita("MainA.tex")
