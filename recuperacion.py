import os

import psycopg

from embeddings import generar_embedding


def recuperar(pregunta: str, k: int = 3):
    vector = generar_embedding(pregunta)
    vector_sql = "[" + ",".join(str(x) for x in vector) + "]"

    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        resultados = conn.execute("""
            SELECT fragmento_id, fuente, texto,
                   embedding <=> %s::vector AS distancia
            FROM fragmentos
            ORDER BY distancia
            LIMIT %s
        """, (vector_sql, k)).fetchall()

    return [
        {
            "fragmento_id": id_,
            "fuente": fuente,
            "texto": texto,
            "similitud": 1 - distancia,
        }
        for id_, fuente, texto, distancia in resultados
    ]


if __name__ == "__main__":
    pregunta = "¿Puedo pagar con Bizum?"

    print(f"Pregunta: {pregunta}\n")

    for resultado in recuperar(pregunta):
        print(f"Similitud: {resultado['similitud']:.3f}")
        print(f"Fuente: {resultado['fuente']}")
        print(f"Texto: {resultado['texto']}\n")