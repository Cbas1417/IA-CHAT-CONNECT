from google import genai
import os
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))

models_to_test = [
    "models/gemini-1.5-flash",
    "models/gemini-1.5-flash-8b",
    "models/gemini-2.0-flash-lite-preview-02-05"
]

print(f"--- VERIFICACIÓN DE NUEVA API KEY ({os.getenv('GEMINI_API_KEY')[:10]}...) ---")

for m in models_to_test:
    try:
        print(f"Probando {m}...", end=" ", flush=True)
        response = client.models.generate_content(model=m, contents="Hola, responde con 'OK' si recibes esto.")
        if response.text:
            print(f"EXITO ✅ -> {response.text.strip()}")
        else:
            print("RESPUESTA VACÍA ❓")
    except Exception as e:
        print(f"FALLO ❌: {str(e)[:100]}")

print("\nConclusión: Si al menos uno dice EXITO, la nueva API Key funciona y el proyecto está listo.")
