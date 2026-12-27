import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODELO = os.environ["EMBEDDING_MODEL_ID"]
DIMENSIONES = int(os.environ["EMBEDDING_DIMENSIONS"])

client = genai.Client(
    vertexai=True,
    project=os.environ["GOOGLE_CLOUD_PROJECT"],
    location=os.environ["GOOGLE_CLOUD_LOCATION"],
)


def generar_embedding(texto: str) -> list[float]:
    respuesta = client.models.embed_content(
        model=MODELO,
        contents=texto,
        config=types.EmbedContentConfig(
            output_dimensionality=DIMENSIONES,
        ),
    )

    vector = respuesta.embeddings[0].values

    if len(vector) != DIMENSIONES:
        raise ValueError(f"Dimensión inesperada: {len(vector)}")

    return vector


if __name__ == "__main__":
    texto = "Aceptamos tarjetas de crédito, PayPal y Bizum."
    vector = generar_embedding(texto)

    print(f"Modelo: {MODELO}")
    print(f"Dimensiones: {len(vector)}")
    print(f"Primeros valores: {vector[:5]}")