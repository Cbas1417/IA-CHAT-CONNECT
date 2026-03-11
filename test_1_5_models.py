from google import genai
import os
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))

for m_name in ['models/gemini-1.5-flash', 'models/gemini-1.5-flash-8b', 'models/gemini-1.5-pro']:
    try:
        print(f"Probando {m_name}...", end=" ", flush=True)
        response = client.models.generate_content(model=m_name, contents="hi")
        if response.text:
            print("EXITO ✅")
        else:
            print("RESPUESTA VACÍA ❓")
    except Exception as e:
        print(f"FALLO ❌: {str(e)[:100]}")
