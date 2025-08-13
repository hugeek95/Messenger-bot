import os, requests
from flask import Flask, request, jsonify
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")
WIT_TOKEN = os.environ["WIT_TOKEN"]

SEND_API = "https://graph.facebook.com/v20.0/me/messages"

def send_text(psid, text):
    data = {
        "recipient": {"id": psid},
        "message": {"text": text}
    }
    r = requests.post(
        SEND_API,
        params={"access_token": PAGE_ACCESS_TOKEN},
        json=data,
        timeout=30
    )
    r.raise_for_status()
    return r.json()

# 1) Verificación del webhook
@app.get("/webhook")
def verify():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200
    return "Forbidden", 403

# 2) Recepción de eventos y eco simple
@app.post("/webhook")
def incoming():
    payload = request.get_json()
    for entry in payload.get("entry", []):
        for evt in entry.get("messaging", []):
            sender = evt.get("sender", {}).get("id")
            if not sender:
                continue

            # Mensaje de texto
            msg = evt.get("message")
            if msg and "text" in msg:
                text = msg["text"]
                reply = f"Me dijiste: {text}"
                try:
                    send_text(sender, reply)
                except Exception as e:
                    print("Send error:", e)
    return jsonify(success=True), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
