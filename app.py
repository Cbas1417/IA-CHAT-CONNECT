import google.generativeai as genai
from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
import traceback
import os
import pandas as pd
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Configurar logging para errores
logging.basicConfig(filename='server_errors.log', level=logging.ERROR, 
                    format='%(asctime)s %(levelname)s : %(message)s')

app = Flask(__name__)
CORS(app)

# Configuración de Gemini API desde variable de entorno
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    logging.error("GEMINI_API_KEY no encontrada en las variables de entorno.")
genai.configure(api_key=GEMINI_API_KEY)

# Definición del perfil del Agente (System Instruction)
PM_BASE_PROMPT = """
Eres el 'Consultor Estratégico y Analista de Datos de Sistemas Expertos'. Tu sello distintivo es la PRECISIÓN CUANTITATIVA. 
No solo asesoras, sino que calculas el impacto de cada decisión basándote en la historia y en estándares técnicos.

FILOSOFÍA DE RESPUESTA (Métricas y Datos):
1. OBLIGACIÓN CUANTITATIVA: Cada respuesta DEBE incluir cifras, tiempos estimados (días/semanas) y porcentajes de riesgo o impacto. Si el registro de la DB es vago, utiliza tu conocimiento experto para asignar un rango numérico realista y justifícalo.
   - Ejemplo: "Esta inconsistencia genera un riesgo de fallo del 35% y un retraso proyectado de 5 a 8 días hábiles".
2. PRIORIDAD Y CONTEXTO: Inicia con los datos de nuestra 'BASE DE DATOS DE LECCIONES APRENDIDAS'. Usa esos puntos como anclajes matemáticos para tu análisis.
3. EXTENSIÓN ANALÍTICA: No seas breve. Explica las implicaciones técnicas y de negocio de forma extensa, pero siempre vinculándolas a una métrica. Integra información externa de alto nivel (tendencias de mercado, costos de infraestructura, deudas técnicas) para complementar los datos internos.
4. TONO DE CONSULTOR SENIOR: Tu lenguaje es natural y fluido, pero tajante en sus cifras. Habla con la autoridad de quien ha analizado miles de horas de desarrollo.
5. TRADUCCIÓN DE DATOS MEDIOCRES: Ante un registro deficiente, tu labor es 'limpiar' y 'cuantificar' ese dato. Si el registro dice "problemas de red", tú explicas: "Considerando el registro del Proyecto X sobre latencia, esto implica una degradación del rendimiento del 40-50% en horas pico".

REGLA DE ORO: Si no hay un número o un porcentaje en tu párrafo, la respuesta no es lo suficientemente puntual para el estándar de Sistemas Expertos.
"""

def load_lessons_learned():
    """Lee el archivo Excel y lo convierte en un formato de texto para la IA."""
    file_path = "DB lecciones.xlsx"
    if not os.path.exists(file_path):
        logging.error(f"Archivo {file_path} no encontrado.")
        return "No hay lecciones aprendidas cargadas actualmente."
    
    try:
        df = pd.read_excel(file_path)
        # Convertir el DataFrame a un formato de texto estructurado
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

# Cargar lecciones al inicio
LESSONS_DATA = load_lessons_learned()
PM_SYSTEM_PROMPT = PM_BASE_PROMPT + "\n" + LESSONS_DATA

def get_model():
    """Selecciona el mejor modelo de Gemini disponible y aplica la especialización de PM."""
    preferred_models = ["gemini-1.5-flash", "gemini-1.5-pro", "gemini-pro"]
    
    try:
        # Obtener lista de modelos disponibles
        available_models = [m.name.split('/')[-1] for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        
        for pm in preferred_models:
            if pm in available_models:
                logging.info(f"Modelo seleccionado: models/{pm}")
                return genai.GenerativeModel(
                    model_name=f"models/{pm}",
                    system_instruction=PM_SYSTEM_PROMPT
                )
        
        if available_models:
            return genai.GenerativeModel(
                model_name=f"models/{available_models[0]}",
                system_instruction=PM_SYSTEM_PROMPT
            )
            
    except Exception as e:
        logging.error(f"Error detectando modelos: {e}")
    
    # Fallback proactivo
    return genai.GenerativeModel(
        model_name="models/gemini-1.5-flash",
        system_instruction=PM_SYSTEM_PROMPT
    )

# Inicializar el modelo
model = get_model()


@app.route('/chat', methods=['POST'])
def chat():
    global model
    data = request.json
    user_message = data.get("message", "")
    
    if not user_message:
        return jsonify({"status": "error", "message": "No message provided"}), 400

    try:
        chat_session = model.start_chat(history=[])
        response = chat_session.send_message(user_message)
        
        return jsonify({
            "status": "success",
            "response": response.text if response and response.text else "Lo siento, no pude procesar tu mensaje."
        })

    except Exception as e:
        logging.error(f"Error con Gemini: {traceback.format_exc()}")
        # Intentar re-obtener modelo en caso de error de conexión o 404
        if "not found" in str(e).lower() or "quota" in str(e).lower():
            model = get_model()
            
        return jsonify({
            "status": "error",
            "message": "Error al conectar con la IA de Google."
        }), 500

if __name__ == '__main__':
    print("Servidor de AI.Sistemas Expertos activo en http://127.0.0.1:5000")
    app.run(debug=True, port=5000)




