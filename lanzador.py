import subprocess

# Archivo original
archivo_original = "MainA.tex"

# Sufijos de salida
salidas = ["MainB.tex", "MainC.tex", "MainD.tex"]

for salida in salidas:
    print(f"🔁 Generando {salida} a partir de {archivo_original}...")
    try:
        subprocess.run(["python", "principal.py", archivo_original, salida], check=True)
        print(f"✅ {salida} generado correctamente.\n")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error al generar {salida}: {e}\n")
