import os
from flask import Flask, request, jsonify
from openai import OpenAI
import logging

# --- CONFIGURACIÓN ---
# La clave se leerá de las variables de entorno de Render (Seguridad máxima)
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")

# TU MODELO ELEGIDO (NO LO TOCAMOS)
MODELO = "openrouter/free"

# Configuración de logs
logging.basicConfig(level=logging.INFO)

app = Flask(__name__)

# Configurar el cliente OpenRouter
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)

print(f"☁️ Conectando con OpenRouter (Modelo: {MODELO})...")

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        
        # 1. Validar mensaje del iPod
        if not data or 'messages' not in data:
            return jsonify({"error": "Formato inválido"}), 400

        user_message = data['messages'][-1]['content']
        print(f"\n📩 iPod dice: {user_message}")

        # 2. Enviar a OpenRouter
        completion = client.chat.completions.create(
            extra_headers={
                "HTTP-Referer": "https://ipod-intelligence.onrender.com",
                "X-Title": "iPod Intelligence",
            },
            model=MODELO,
            messages=data['messages'],
            max_tokens=200, 
        )

        ai_reply = completion.choices[0].message.content
        print(f"🚀 OpenRouter responde: {ai_reply[:50]}...")

        # 3. Empaquetar respuesta para el iPod
        formatted_response = {
            "choices": [
                {
                    "message": {
                        "content": ai_reply
                    }
                }
            ]
        }

        return jsonify(formatted_response)

    except Exception as e:
        print(f"❌ ERROR: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # ESTO ES CRUCIAL PARA LA NUBE:
    # Render nos asigna un puerto aleatorio en la variable 'PORT'.
    # Si no lo usamos, la web fallará a los 60 segundos.
    port = int(os.environ.get("PORT", 5000))
    print(f"📡 Servidor LISTO en puerto {port}...")
    app.run(host='0.0.0.0', port=port)