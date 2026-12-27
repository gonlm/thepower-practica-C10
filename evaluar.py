import json
from pathlib import Path

from rag import consultar
from recuperacion import recuperar


def evaluar():
    casos = json.loads(
        Path("preguntas_prueba.json").read_text(encoding="utf-8")
    )

    aciertos_decision = 0
    fuentes_correctas = 0

    with open("resultados_prueba.jsonl", "w", encoding="utf-8") as salida:
        for caso in casos:
            pregunta = caso["pregunta"]

            fragmentos = recuperar(pregunta, k=3)
            resultado = consultar(pregunta, fragmentos)

            decision_correcta = (
                resultado["hay_informacion"] == caso["respondible"]
            )

            fuente_correcta = None

            if caso["respondible"]:
                fuente_correcta = any(
                    f["fuente"] == caso["fuente_esperada"]
                    for f in fragmentos
                )

                if fuente_correcta:
                    fuentes_correctas += 1

            if decision_correcta:
                aciertos_decision += 1

            registro = {
                "id": caso["id"],
                "pregunta": pregunta,
                "referencia": caso,
                "fragmentos_recuperados": fragmentos,
                "resultado": resultado,
                "decision_correcta": decision_correcta,
                "fuente_esperada_recuperada": fuente_correcta,
            }

            salida.write(json.dumps(registro, ensure_ascii=False) + "\n")
            salida.flush()

            print(
                f"{caso['id']} | "
                f"Decisión correcta: {decision_correcta} | "
                f"Fuente recuperada: {fuente_correcta}"
            )

    respondibles = sum(c["respondible"] for c in casos)

    print("\n--- Resumen ---")
    print(f"Casos evaluados: {len(casos)}")
    print(f"Decisiones correctas: {aciertos_decision}/{len(casos)}")
    print(f"Fuente esperada recuperada: {fuentes_correctas}/{respondibles}")
    print("Resultados guardados en resultados_prueba.jsonl")


if __name__ == "__main__":
    evaluar()