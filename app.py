import os, requests
from flask import Flask, request, jsonify
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")
WIT_TOKEN = os.environ["WIT_TOKEN"]

SEND_API = "https://graph.facebook.com/v20.0/me/messages"

@app.get("/webhook")
def verify():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200
    return "Forbidden", 403

@app.post("/webhook")
def receive():
    data = request.get_json()
    for entry in data.get("entry", []):
        for event in entry.get("messaging", []):
            psid = event["sender"]["id"]
            if "message" in event and "text" in event["message"]:
                text = event["message"]["text"]
                # NLU con Wit
                r = requests.get(
                    "https://api.wit.ai/message",
                    params={"v": "20240304", "q": text},
                    headers={"Authorization": f"Bearer {WIT_TOKEN}"}
                ).json()
                intent = (r.get("intents") or [{}])[0].get("name", "fallback")
                # ...decidir respuesta según intent/entities...
                if intent == "Saludo":
                    send_text(psid, "Hola, parece que tienes una consulta de salud. ¿Cómo puedo ayudarte?")
                elif intent == "citas":
                    send_text(psid, "¿Quieres agendar una cita? Por favor, proporciona más detalles.")
                elif intent == "recomendaciones":
                    send_text(psid, "¿Buscas una recomendación? ¿Sobre qué tema?")
                elif intent == "reagendar":
                    send_text(psid, "¿Quieres reagendar una cita? ¿Para cuándo?")
                elif intent == "cancelar_cita":
                    send_text(psid, "¿Quieres cancelar una cita? ¿Cuál es el motivo?")
                elif intent == "adios":
                    send_text(psid, "¡Hasta luego! Si necesitas algo más, no dudes en contactarme.")
                elif intent == "asesor":
                    send_text(psid, "Parece que necesitas hablar con un especialista. Espere un momento o si prefiere comuníquese al 01 800 911 2000.")
                elif intent == "horarios":  
                    send_text(psid, "Nuestros horarios son de lunes a viernes de 8:00 a 20:00 y sábados de 9:00 a 14:00. ¿En qué puedo ayudarte?")  
                else:
                    send_text(psid, "Lo siento, no entendí tu mensaje. ¿Podrías reformularlo?")
                
    return "ok", 200

def send_text(psid, text, quick_replies=None):
    payload = {"recipient": {"id": psid}, "message": {"text": text}}
    if quick_replies:
        payload["message"]["quick_replies"] = quick_replies
    requests.post(
        "https://graph.facebook.com/v23.0/me/messages",
        params={"access_token": PAGE_ACCESS_TOKEN},
        json=payload,
        timeout=10
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
