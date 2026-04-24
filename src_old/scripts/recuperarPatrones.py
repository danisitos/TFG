import glob
import re
from pathlib import Path

def extraer_patron_desde_tex(tex: str) -> list[str]:
    bloques = re.findall(
        r"\\begin\{pregunta\}(.*?)\\end\{pregunta\}",
        tex,
        flags=re.S
    )

    respuestas = []
    for bloque in bloques:
        m_enum = re.search(
            r"\\begin\{enumerate\}.*?\\end\{enumerate\}",
            bloque,
            flags=re.S
        )
        if not m_enum:
            continue

        items = re.findall(
            r"\\item\s+(.*?)(?=\\item|\\end\{enumerate\})",
            m_enum.group(0),
            flags=re.S
        )

        for idx, item in enumerate(items):
            if "\\textbf" in item:
                respuestas.append(chr(ord("a") + idx))
                break
        else:
            respuestas.append("?")

    return respuestas


if __name__ == "__main__":
    salida = Path("patron.txt")
    lineas = []
#Cuidado con esto, a lo mejor hay que cambiarlo
    for archivo in glob.glob("Main[A-D].tex"):
        tex = Path(archivo).read_text(encoding="utf-8")
        patron = extraer_patron_desde_tex(tex)

        nombre = Path(archivo).stem
        lineas.append(f"{nombre} : {','.join(patron)}")

    salida.write_text("\n".join(lineas), encoding="utf-8")
    print(f"Patrón generado en {salida}")
