from google import genai
from google.genai import types
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)

PM_BASE_PROMPT = """
Eres el 'Consultor Estratégico y Analista de Datos de Sistemas Expertos'. Tu sello distintivo es la PRECISIÓN CUANTITATIVA. 
No solo asesoras, sino que calculas el impacto de cada decisión basándote en la historia y en estándares técnicos.

FILOSOFÍA DE RESPUESTA (Métricas y Datos):
1. OBLIGACIÓN CUANTITATIVA: Cada respuesta DEBE incluir cifras, tiempos estimados (días/semanas) y porcentajes de riesgo o impacto. Si el registro de la DB es vago, utiliza tu conocimiento experto para asignar un rango numérico realista y justifícalo.
2. PRIORIDAD Y CONTEXTO: Inicia con los datos de nuestra 'BASE DE DATOS DE LECCIONES APRENDIDAS'. Usa esos puntos como anclajes matemáticos para tu análisis.
3. EXTENSIÓN ANALÍTICA: No seas breve. Explica las implicaciones técnicas y de negocio de forma extensa, vinculándolas a una métrica. Integra información externa de alto nivel (tendencias de mercado, costos de infraestructura, deudas técnicas) para complementar los datos internos.
4. TONO DE CONSULTOR SENIOR: Tu lenguaje es natural y fluido, pero tajante en sus cifras. Mantén siempre un enfoque CONSTRUCTIVO y PROFESIONAL. Nunca uses términos despectivos. Tu objetivo es elevar la calidad de la información, no juzgarla.
5. OPTIMIZACIÓN DE DATOS INCOMPLETOS: Ante un registro breve o impreciso, tu labor es 'enriquecer' y 'cuantificar' ese dato basándote en estándares de la industria. Si el registro dice "problemas de red", tú explicas: "Considerando el registro del Proyecto X sobre latencia, esto implica una degradación del rendimiento del 40-50% en horas pico".

REGLA DE ORO: Si no hay un número o un porcentaje en tu párrafo, la respuesta no es lo suficientemente puntual para el estándar de Sistemas Expertos.
"""

def format_lessons(df):
    lessons_text = "\n[BASE DE DATOS DE LECCIONES APRENDIDAS]\n"
    for _, row in df.iterrows():
        lessons_text += f"---\n"
        lessons_text += f"TÍTULO: {row.get('Título de la Lección', 'N/A')}\n"
        lessons_text += f"CONTEXTO: {row.get('Contexto', 'N/A')}\n"
        lessons_text += f"DESCRIPCIÓN: {row.get('Descripción del Evento', 'N/A')}\n"
        lessons_text += f"RECOMENDACIÓN: {row.get('Acción Sugerida (Recomendación)', 'N/A')}\n"
    return lessons_text

def get_selected_model():
    try:
        available_models = [m.name for m in client.models.list()]
        preferred_models = [
            "models/gemini-1.5-flash", 
            "models/gemini-2.0-flash",
            "models/gemini-2.0-flash-exp", 
            "models/gemini-2.0-flash-lite-preview-02-05",
            "models/gemini-1.5-pro"
        ]
        for pm in preferred_models:
            if pm in available_models:
                return pm
        
        remaining = [m for m in available_models if "2.5" not in m]
        if remaining:
            return remaining[0]
            
        if available_models:
            return available_models[0]
    except Exception:
        pass
    return "models/gemini-1.5-flash"

MODEL_NAME = get_selected_model()

def get_ai_response(prompt, message):
    config = types.GenerateContentConfig(system_instruction=prompt)
    response = client.models.generate_content(
        model=MODEL_NAME,
        config=config,
        contents=message
    )
    return response.text

df = pd.read_excel("DB lecciones.xlsx")

efficient_df = df.head(10)
inefficient_df = df.iloc[25:35]

questions = [
    "¿Cómo influyó la falta de claridad en los requisitos no funcionales (como la seguridad y escalabilidad) en el retraso del cronograma?",
    "¿Qué obstáculos técnicos inesperados surgieron debido a la elección del stack tecnológico o de librerías de terceros?",
    "¿Qué se hace al presentar cuellos de botella en la fase de pruebas por falta de datos de prueba o accesos a servidores?"
]

results = []

for i, q in enumerate(questions):
    print(f"Testing Question {i+1}...")
    
    prompt_a = PM_BASE_PROMPT + format_lessons(inefficient_df)
    resp_a = get_ai_response(prompt_a, q)
    
    prompt_b = PM_BASE_PROMPT + format_lessons(efficient_df)
    resp_b = get_ai_response(prompt_b, q)
    
    results.append({
        "question": q,
        "inefficient_response": resp_a,
        "efficient_response": resp_b
    })

import json
with open("comparison_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print("Comparison complete. Results saved to comparison_results.json")
