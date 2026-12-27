import hashlib
import re
from pathlib import Path


def limpiar_texto(texto: str) -> str:
    # Eliminar los símbolos de los encabezados Markdown
    texto = re.sub(r"(?m)^#{1,6}\s+", "", texto)

    # Normalizar espacios y saltos de línea
    return " ".join(texto.split())


def fragmentar(texto: str, tamano: int = 30, solapamiento: int = 5):
    palabras = texto.split()
    fragmentos = []
    inicio = 0

    while inicio < len(palabras):
        fin = min(inicio + tamano, len(palabras))
        fragmentos.append(" ".join(palabras[inicio:fin]))

        if fin == len(palabras):
            break

        inicio = fin - solapamiento

    return fragmentos


def leer_documentos(carpeta: str = "documentos"):
    resultado = []

    for archivo in sorted(Path(carpeta).glob("*.md")):
        documento_id = archivo.stem.split("_")[0]

        texto = archivo.read_text(encoding="utf-8")
        texto = limpiar_texto(texto)

        for numero, fragmento in enumerate(fragmentar(texto), 1):
            huella = hashlib.sha256(
                fragmento.encode("utf-8")
            ).hexdigest()[:10]

            resultado.append({
                "documento_id": documento_id,
                "fragmento_id": f"{documento_id}-{numero:03d}-{huella}",
                "fuente": archivo.name,
                "texto": fragmento,
            })

    return resultado


if __name__ == "__main__":
    fragmentos = leer_documentos()

    for fragmento in fragmentos:
        print(f"\nID: {fragmento['fragmento_id']}")
        print(f"Fuente: {fragmento['fuente']}")
        print(f"Texto: {fragmento['texto']}")

    print(f"\nTotal de fragmentos: {len(fragmentos)}")