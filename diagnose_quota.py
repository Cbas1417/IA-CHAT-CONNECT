from google import genai
import os
from dotenv import load_dotenv
import logging

load_dotenv()
client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))

print("--- DIAGNÓSTICO DE CUOTA ---")
models = [m.name for m in client.models.list()]
print(f"Total modelos encontrados: {len(models)}")

working_models = []
for m_name in models:
    try:
        print(f"Probando {m_name}...", end=" ", flush=True)
        # Usar un prompt minimalista para no gastar tokens
        response = client.models.generate_content(model=m_name, contents="hi")
        if response.text:
            print("EXITO ✅")
            working_models.append(m_name)
    except Exception as e:
        err_msg = str(e)
        if "429" in err_msg:
            print("FALLO (429 - Sin Cuota) ❌")
        elif "404" in err_msg:
            print("FALLO (404 - No Encontrado) ❌")
        else:
            print(f"FALLO ({err_msg[:30]}) ❌")

print("\n--- RESUMEN ---")
if working_models:
    print(f"Modelos con cuota activa: {working_models}")
else:
    print("No se encontró ningún modelo con cuota activa. Esto sugiere un problema con la API Key o la región.")
