import os
import sys

from dotenv import load_dotenv

from recuperacion import recuperar
from generacion import generar_respuesta

load_dotenv()


def consultar(pregunta: str, fragmentos=None) -> dict:
    umbral = float(os.environ["SIMILITUD_MINIMA"])

    if fragmentos is None:
        fragmentos = recuperar(pregunta, k=3)

    if not fragmentos or fragmentos[0]["similitud"] < umbral:
        return {
            "respuesta": "No hay información suficiente en los documentos.",
            "fuentes": [],
            "hay_informacion": False,
        }

    resultado = generar_respuesta(pregunta, fragmentos)

    # Comprobar que Gemini solo cita fragmentos recuperados
    fuentes_validas = {
        f["fragmento_id"]: f["fuente"]
        for f in fragmentos
    }

    citas = resultado["fuentes"]

    if (
        not resultado["hay_informacion"]
        or not citas
        or any(cita not in fuentes_validas for cita in citas)
    ):
        return {
            "respuesta": "No hay información suficiente en los documentos.",
            "fuentes": [],
            "hay_informacion": False,
        }

    return {
        "respuesta": resultado["respuesta"],
        "fuentes": [
            {
                "fragmento_id": cita,
                "archivo": fuentes_validas[cita],
            }
            for cita in citas
        ],
        "hay_informacion": True,
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Uso: python rag.py "Tu pregunta"')
        sys.exit(1)

    pregunta = " ".join(sys.argv[1:])
    resultado = consultar(pregunta)

    print(f"\nPregunta: {pregunta}")
    print(f"\nRespuesta: {resultado['respuesta']}")
    print("\nFuentes:")

    for fuente in resultado["fuentes"]:
        print(f"- {fuente['archivo']} ({fuente['fragmento_id']})")

    if not resultado["fuentes"]:
        print("- Ninguna")