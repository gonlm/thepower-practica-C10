from recuperacion import recuperar

preguntas = [
    ("¿Cuántos días tengo para devolver un producto?", True),
    ("¿Cuánto tarda el transporte nacional?", True),
    ("¿Aceptáis pagos con tarjeta?", True),
    ("¿Qué necesito para solicitar una revisión en garantía?", True),
    ("¿Vendéis muebles de oficina?", False),
    ("¿Cuál es vuestra dirección postal?", False),
    ("¿Ofrecéis financiación a doce meses?", False),
    ("¿Cómo solicito una factura con IVA desglosado?", False),
]

for pregunta, respondible in preguntas:
    fragmentos = recuperar(pregunta, k=1)

    print(f"\nPregunta: {pregunta}")
    print(f"Respondible según los documentos: {respondible}")

    if fragmentos:
        mejor = fragmentos[0]
        print(f"Similitud: {mejor['similitud']:.3f}")
        print(f"Fuente: {mejor['fuente']}")