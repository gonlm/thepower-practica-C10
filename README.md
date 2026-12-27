# Práctica 10 · Chatbot RAG

Chatbot de atención al cliente de Nébula Shop. Recupera fragmentos de una colección de documentos Markdown y utiliza Gemini en Google Cloud para responder con fuentes. Si no encuentra información suficiente, se abstiene.

## Contenido

- `documentos/` contiene los documentos sintéticos.
- `procesar_documentos.py` limpia los textos y los divide en fragmentos de 30 palabras con 5 de solapamiento. Genera identificadores a partir del documento, el número de fragmento y una huella del texto.
- `embeddings.py` genera vectores de 768 dimensiones con Gemini Embedding 2.
- `schema.sql` crea la tabla de fragmentos y el índice HNSW de pgvector.
- `ingestar.py` guarda los fragmentos y sus vectores en PostgreSQL.
- `recuperacion.py` busca los fragmentos más próximos mediante distancia coseno.
- `generacion.py` solicita una respuesta estructurada a Gemini.
- `rag.py` conecta la recuperación y la generación, aplica el umbral y comprueba los identificadores de las fuentes.
- `validacion.py` permite explorar las puntuaciones de validación.
- `preguntas_prueba.json` contiene las 20 preguntas de prueba y sus referencias.
- `evaluar.py` ejecuta la evaluación y guarda los resultados en `resultados_prueba.jsonl`.

## Preparación

Se necesita Python, PostgreSQL con pgvector y un proyecto de Google Cloud con Vertex AI habilitado y acceso a los modelos. Las llamadas a Google Cloud pueden generar costes.

Instala las dependencias en un entorno virtual. Con uv, desde esta carpeta

```bash
uv venv --python 3.12
uv pip sync --python .venv requirements.txt
source .venv/bin/activate
```

Configura las credenciales de aplicación si aún no están disponibles

```bash
gcloud auth application-default login
```

Crea un archivo local `.env` con los valores de tu entorno. No lo subas a GitHub. Este ejemplo usa PostgreSQL accesible en el puerto local 5433 y una base de datos llamada `rag_practica_c10`.

```ini
GOOGLE_CLOUD_PROJECT=tu-proyecto
GOOGLE_CLOUD_QUOTA_PROJECT=tu-proyecto
GOOGLE_CLOUD_LOCATION=global
GEN_MODEL_ID=gemini-3.8-flash
EMBEDDING_MODEL_ID=gemini-embedding-2
EMBEDDING_DIMENSIONS=768
DATABASE_URL=postgresql://usuario:contraseña@localhost:5433/rag_practica_c10
SIMILITUD_MINIMA=0.68
```

La base de datos debe existir y el usuario debe tener permisos para crear la extensión y las tablas. Con `psql` disponible y `DATABASE_URL` exportada al entorno de la terminal, ejecuta `psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f schema.sql`. Si la variable solo está en `.env`, puedes aplicar `schema.sql` mediante el cliente de PostgreSQL conectado a esa base.

## Ejecución

```bash
python procesar_documentos.py
python ingestar.py
python rag.py "¿Puedo pagar con Bizum?"
python rag.py "¿Cuál es vuestra dirección postal?"
```

El chatbot admite preguntas libres sobre la colección. Estos ejemplos permiten comprobar la respuesta con fuentes y la abstención cuando falta información. Para hacer otra consulta, ejecuta `python rag.py "Tu pregunta"`.

Para repetir la evaluación, proceder de la siguiente manera:

```bash
python evaluar.py
```

Este comando sobrescribe `resultados_prueba.jsonl` y realiza llamadas a Google Cloud. Conserva una copia de los resultados anteriores si necesitas compararlos.

## Recuperación y abstención

Se recuperan los tres fragmentos con menor distancia coseno. La similitud mostrada se calcula como "1 - la distancia". Si la mejor similitud es inferior a 0,68, el sistema se abstiene antes de generar la respuesta. En caso contrario, Gemini recibe los fragmentos y puede indicar que falta información.

El umbral de similitud coseno (0,68) se eligió con ocho preguntas de validación. En esa muestra conservó tres de cuatro preguntas respondibles y rechazó las cuatro sin respuesta. La similitud no garantiza que el texto responda a la pregunta.

El sistema trata los fragmentos como datos no confiables en las instrucciones de generación y comprueba que las citas devueltas pertenezcan a los fragmentos recuperados. El objetivo es intentar evitar "prompt injection". De todas maneras, estas medidas, aunque reducen riesgos,no garantizan la ausencia de instrucciones maliciosas ni que cada afirmación esté respaldada.

## Resultados

La prueba contiene 14 preguntas respondibles y 6 sin información suficiente.

| Métrica | Resultado |
| --- | --- |
| Decisiones correctas | 19/20 (95 %) |
| Fuente esperada entre los tres fragmentos recuperados | 14/14 (100 %) |
| Preguntas respondibles contestadas, sin valorar la calidad | 13/14 (92,86 %) |
| Respuestas completas según revisión manual | 12/14 (85,71 %) |
| Preguntas sin información rechazadas | 6/6 (100 %) |

En T03, sobre el pago en efectivo, la fuente correcta apareció entre los resultados, pero la similitud de 0,642 quedó por debajo del umbral. El sistema se abstuvo aunque el documento indicaba que no se acepta efectivo.

En T16, sobre el teléfono de atención, la similitud de 0,693 superó el umbral. Gemini se abstuvo porque los documentos no incluían un teléfono.

La revisión de las respuestas muestra que T09 indica el plazo de procesamiento del reembolso, que puede diferir del momento en que el dinero llega al cliente. Las métricas de decisión y recuperación no miden automáticamente la exactitud de cada afirmación.

La muestra es pequeña y contiene preguntas cercanas a las de validación. Se conservan las preguntas de prueba y el umbral utilizados para reflejar los resultados obtenidos.

## Versiones y revisión de calidad

`manifiesto_evaluacion.json` registra las huellas SHA-256 de los documentos, preguntas, código, dependencias y resultados, junto con los modelos y parámetros de la configuración local. Se generó después de la evaluación y permite identificar los archivos entregados. No registra credenciales.

`revision_respuestas.md` recoge la revisión manual de los 20 casos. De las 14 preguntas respondibles, 12 recibieron una respuesta completa, una recibió una respuesta parcial (T09) y una fue rechazada (T03). Los 19/20 aciertos de decisión miden si se respondió o se rechazó según correspondía.
