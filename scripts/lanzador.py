import subprocess

# Archivo original
archivo_original = "examples/MainA.tex"

# Sufijos de salida
salidas = ["output/tex/MainB.tex", "output/tex/MainC.tex", "output/tex/MainD.tex"]

for salida in salidas:
    print(f"🔁 Generando {salida} a partir de {archivo_original}...")
    try:
        subprocess.run(["python", "src/principal.py", archivo_original, salida], check=True)
        print(f"✅ {salida} generado correctamente.\n")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error al generar {salida}: {e}\n")

