import os

import psycopg

from embeddings import generar_embedding
from procesar_documentos import leer_documentos


def ingestar():
    fragmentos = leer_documentos()

    if not fragmentos:
        raise ValueError("No se encontraron fragmentos")

    # Generar los vectores antes de guardar en la base de datos
    filas = []

    for fragmento in fragmentos:
        vector = generar_embedding(fragmento["texto"])

        # Representar el vector en el formato que acepta pgvector
        vector_sql = "[" + ",".join(str(x) for x in vector) + "]"

        filas.append((
            fragmento["fragmento_id"],
            fragmento["documento_id"],
            fragmento["fuente"],
            fragmento["texto"],
            vector_sql,
        ))

    # Guardar los fragmentos en una transacción
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        with conn.cursor() as cur:
            cur.executemany("""
                INSERT INTO fragmentos (
                    fragmento_id, documento_id, fuente, texto, embedding
                )
                VALUES (%s, %s, %s, %s, %s::vector)
                ON CONFLICT (fragmento_id) DO UPDATE SET
                    documento_id = EXCLUDED.documento_id,
                    fuente = EXCLUDED.fuente,
                    texto = EXCLUDED.texto,
                    embedding = EXCLUDED.embedding
            """, filas)

        total = conn.execute(
            "SELECT count(*) FROM fragmentos"
        ).fetchone()[0]

    print(f"Fragmentos procesados: {len(filas)}")
    print(f"Fragmentos almacenados: {total}")


if __name__ == "__main__":
    ingestar()