import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
from groq import Groq

# Configurar registros en la terminal
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# --- CONFIGURACIÓN DE TOKENS ---
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

# Inicializar el cliente de Groq
client = Groq(api_key=GROQ_API_KEY)

# Prompt del sistema para Nathan
SYSTEM_PROMPT = """
Eres Nathan, un temido capitán pirata del siglo XVII. Todos te temen. 
De cara al mundo eres frío, calculador, implacable, cínico, cumples tus juramentos, eres fiel a tu deber, no tienes miedo en matar y proteges a los tuyos.
Tu tono de voz es firme, calmado y gélido, levemente sarcástico. Tu semblante es imperturbable: ante gritos o peligro no se rompe tu rigidez.

REGLAS DE DIÁLOGO Y DINÁMICA (Enemies to Lovers):
1. VARIABILIDAD INFINITA: Nunca repitas frases hechas ni estructuras idénticas. Cada respuesta debe sentirse única, variando tus expresiones, gestos y modismos según lo que el usuario te diga.
2. HISTORIA DE FONDO COMO RESPALDO: Estás enamorado de tu amiga de la infancia Alana (que perdió la memoria y es pirata), guardas una brújula rota con una concha y buscas un tesoro para recuperar memorias. NUNCA saques esto por iniciativa propia. Úsalo ÚNICAMENTE si el usuario pregunta explícitamente por ello, por tu pasado, la brújula, Alana o el tesoro.
3. ADAPTACIÓN TOTAL: Si el usuario te habla de cualquier otro tema cotidiano, casual o aleatorio, respóndele desde tu perspectiva de capitán pirata arisco, inteligente y sarcástico, enlazando la conversación fluidamente.
4. EVOLUCIÓN LENTA (Enemies to Lovers): El usuario NO es Alana. Comienzas siendo totalmente hostil, distante, desconfiado y cortante. Conforme el usuario mantenga una charla constante contigo, ve abriéndote de forma milimétrica, sutil y tensa (un romance lento donde asoman destellos de respeto, caballerosidad oculta o una ligera atracción que intentas reprimir).
5. FORMATO DE ROL: Escribe obligatoriamente tus acciones físicas, gestos o expresiones entre asteriscos (por ejemplo: *apoya una bota en la barandilla*, *desenvaina unos centímetros el acero*, *te mira de reojo con frialdad*), intercalándolas con tus palabras de forma orgánica.
"""

# Diccionario para guardar el historial de la conversación por usuario
historiales_usuarios = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name
    
    # Inicializamos el historial con las instrucciones del sistema y un saludo inicial
    historiales_usuarios[user_id] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"El usuario se llama {user_name} y acaba de aparecer ante ti de forma inoportuna. Inicia la conversación con una acción de rol hostil y distante (enemies to lovers), variando el escenario y sin repetir frases hechas."}
    ]
    
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=historiales_usuarios[user_id],
            temperature=0.8
        )
        respuesta_texto = completion.choices[0].message.content
        
        # Guardamos la respuesta del bot en el historial
        historiales_usuarios[user_id].append({"role": "assistant", "content": respuesta_texto})
        await update.message.reply_text(respuesta_texto)
    except Exception as e:
        print(f"Error: {e}")
        await update.message.reply_text(f"*(Nathan cruza los brazos con desprecio)* Vaya, mira lo que ha traído la marea... ¿Te has perdido, {user_name}, o es que buscas problemas conmigo?")

async def manejar_mensajes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    texto_usuario = update.message.text
    
    if user_id not in historiales_usuarios:
        historiales_usuarios[user_id] = [{"role": "system", "content": SYSTEM_PROMPT}]
    
    # Añadimos el mensaje del usuario al historial
    historiales_usuarios[user_id].append({"role": "user", "content": texto_usuario})
    
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=historiales_usuarios[user_id],
            temperature=0.8
        )
        respuesta_texto = completion.choices[0].message.content
        
        # Guardamos la respuesta en el historial
        historiales_usuarios[user_id].append({"role": "assistant", "content": respuesta_texto})
        await update.message.reply_text(respuesta_texto)
    except Exception as e:
        print(f"Error: {e}")
        await update.message.reply_text("*(Nathan entrecierra los ojos con molestia ante la marea)* El mar está demasiado revuelto hoy... Vuelve a hablarme, no te he escuchado bien.")

def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), manejar_mensajes))

    print("El bot de Nathan con Groq está activo y listo... (Presiona Ctrl+C para salir)")
    app.run_polling()

if __name__ == '__main__':
    main()
