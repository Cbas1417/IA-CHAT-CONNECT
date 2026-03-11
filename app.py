from google import genai
from google.genai import types
from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
import traceback
import os
import time
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(filename='server_errors.log', level=logging.INFO, 
                    format='%(asctime)s %(levelname)s : %(message)s')

app = Flask(__name__)
CORS(app)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    logging.error("GEMINI_API_KEY no encontrada en las variables de entorno.")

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

def load_lessons_learned():
    file_path = "DB lecciones.xlsx"
    if not os.path.exists(file_path):
        logging.error(f"Archivo {file_path} no encontrado.")
        return "No hay lecciones aprendidas cargadas actualmente."
    
    try:
        df = pd.read_excel(file_path)
        lessons_text = "\n[BASE DE DATOS DE LECCIONES APRENDIDAS]\n"
        for _, row in df.iterrows():
            lessons_text += f"---\n"
            lessons_text += f"TÍTULO: {row.get('Título de la Lección', 'N/A')}\n"
            lessons_text += f"TEMA: {row.get('Tema Principal', 'N/A')}\n"
            lessons_text += f"SUBTEMA: {row.get('Subtema', 'N/A')}\n"
            lessons_text += f"PROYECTO: {row.get('Nombre del Proyecto', 'N/A')}\n"
            lessons_text += f"CONTEXTO: {row.get('Contexto', 'N/A')}\n"
            lessons_text += f"DESCRIPCIÓN: {row.get('Descripción del Evento', 'N/A')}\n"
            lessons_text += f"RECOMENDACIÓN: {row.get('Acción Sugerida (Recomendación)', 'N/A')}\n"
            lessons_text += f"RESPONSABLES: {row.get('Personas Responsables', 'N/A')}\n"
            lessons_text += f"VALOR: {row.get('Valor de la Lección', 'N/A')}\n"
            lessons_text += f"RESUMEN IA: {row.get('Descripción General (Resumen para IA)', 'N/A')}\n"
        
        return lessons_text
    except Exception as e:
        logging.error(f"Error al leer el Excel: {e}")
        return "Error al cargar las lecciones aprendidas."

LESSONS_DATA = load_lessons_learned()
PM_SYSTEM_PROMPT = PM_BASE_PROMPT + "\n" + LESSONS_DATA

MODEL_NAME = "models/gemini-flash-latest"
print(f"--- INICIO DEL SERVIDOR ---\nMODELO SELECCIONADO: {MODEL_NAME}\n---")

CONFIG = types.GenerateContentConfig(
    system_instruction=PM_SYSTEM_PROMPT
)

# No es necesario inicializar el modelo globalmente como objeto, se usa por nombre en el chat


@app.route('/chat', methods=['POST'])
def chat():
    global MODEL_NAME
    data = request.json
    user_message = data.get("message", "")
    
    if not user_message:
        return jsonify({"status": "error", "message": "No message provided"}), 400

    try:
        logging.info(f"Generando respuesta con modelo único: {MODEL_NAME}")
        
        chat_session = client.chats.create(
            model=MODEL_NAME,
            config=CONFIG
        )
        response = chat_session.send_message(user_message)
        
        return jsonify({
            "status": "success",
            "response": response.text if response and response.text else "Lo siento, no pude procesar tu mensaje."
        })

    except Exception as e:
        error_msg = str(e).lower()
        logging.error(f"Error en el chat: {traceback.format_exc()}")
        
        if "quota" in error_msg or "429" in error_msg or "exhausted" in error_msg:
            return jsonify({
                "status": "error",
                "message": "Límite de mensajes alcanzado. Por favor, intenta de nuevo en unos minutos."
            }), 429

        return jsonify({
            "status": "error",
            "message": "Error al conectar con la IA. Por favor, verifica tu conexión."
        }), 500
    except Exception as e:
        logging.error(f"Error inesperado en /chat: {traceback.format_exc()}")
        return jsonify({"status": "error", "message": "Ocurrió un error interno en el servidor."}), 500


if __name__ == '__main__':
    print("Servidor de AI.Sistemas Expertos activo en http://127.0.0.1:5000")
    app.run(debug=True, port=5000)




