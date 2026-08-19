"""
Servidor Webhook — recebe mensagens do WhatsApp e aciona o agente.
Compatível com: Zapi.io · Evolution API · Twilio
"""

import os
from html import escape
from typing import Any, Mapping, cast
from flask import Flask, request, jsonify
from core.agent import OficinaBotAgent

app: Flask = Flask(__name__)
agente = OficinaBotAgent()

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")


# ──────────────────────────────────────────
#  Helpers de parsing por provedor
# ──────────────────────────────────────────
def parse_zapi(data: dict[str, Any]) -> tuple[str, str] | None:
    """Extrai (telefone, mensagem) do payload da Zapi.io"""
    try:
        phone = data.get("phone", "")
        text = data.get("text", {}).get("message", "")
        if data.get("isGroupMsg"):          # ignora grupos
            return None
        if data.get("fromMe"):              # ignora mensagens enviadas por você
            return None
        return phone, text
    except Exception:
        return None


def parse_evolution(data: dict[str, Any]) -> tuple[str, str] | None:
    """Extrai (telefone, mensagem) do payload da Evolution API"""
    try:
        if data.get("event") != "messages.upsert":
            return None
        msg = data["data"]["message"]
        phone = data["data"]["key"]["remoteJid"].replace("@s.whatsapp.net", "")
        if data["data"]["key"].get("fromMe"):
            return None
        text = (
            msg.get("conversation")
            or msg.get("extendedTextMessage", {}).get("text")
            or ""
        )
        return phone, text
    except Exception:
        return None


def parse_twilio(form: Mapping[str, str]) -> tuple[str, str] | None:
    """Extrai (telefone, mensagem) do payload do Twilio"""
    try:
        phone = form.get("From", "").replace("whatsapp:+", "")
        text = form.get("Body", "")
        return phone, text
    except Exception:
        return None


# ──────────────────────────────────────────
#  Rotas
# ──────────────────────────────────────────
@app.route("/", methods=["GET"])
def health():
    stats = agente.stats_gerais()
    return jsonify({"status": "online", "bot": agente.config["nome"], **stats})


@app.route("/webhook/zapi", methods=["POST"])
def webhook_zapi():
    data = cast(dict[str, Any], request.get_json(silent=True) or {})
    parsed = parse_zapi(data)

    if not parsed:
        return jsonify({"ok": True, "skip": True})

    telefone, mensagem = parsed
    if not mensagem.strip():
        return jsonify({"ok": True, "skip": True})

    resultado = agente.responder(telefone, mensagem)

    # Envia resposta via Zapi
    _enviar_zapi(telefone, resultado["resposta"])

    if resultado["escalada"]:
        _notificar_escalada(telefone, mensagem)

    return jsonify({"ok": True, **resultado})


@app.route("/webhook/evolution", methods=["POST"])
def webhook_evolution():
    data = cast(dict[str, Any], request.get_json(silent=True) or {})
    parsed = parse_evolution(data)

    if not parsed:
        return jsonify({"ok": True, "skip": True})

    telefone, mensagem = parsed
    if not mensagem.strip():
        return jsonify({"ok": True, "skip": True})

    resultado = agente.responder(telefone, mensagem)
    _enviar_evolution(telefone, resultado["resposta"])

    if resultado["escalada"]:
        _notificar_escalada(telefone, mensagem)

    return jsonify({"ok": True, **resultado})


@app.route("/webhook/twilio", methods=["POST"])
def webhook_twilio():
    parsed = parse_twilio(request.form)

    if not parsed:
        return "", 204

    telefone, mensagem = parsed
    if not mensagem.strip():
        return "", 204

    resultado = agente.responder(telefone, mensagem)

    # Twilio espera TwiML como resposta
    twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>{escape(str(resultado['resposta']))}</Message>
</Response>"""
    return twiml, 200, {"Content-Type": "text/xml"}


# Rota de teste manual (sem WhatsApp)
@app.route("/testar", methods=["POST"])
def testar():
    data = cast(dict[str, Any], request.get_json(silent=True) or {})
    telefone = data.get("telefone", "5581900000000")
    mensagem = data.get("mensagem", "")

    if not mensagem:
        return jsonify({"erro": "Campo 'mensagem' obrigatório"}), 400

    resultado = agente.responder(telefone, mensagem)
    return jsonify(resultado)


@app.route("/sessao/<telefone>", methods=["GET"])
def sessao(telefone: str):
    return jsonify(agente.resumo_sessao(telefone))


@app.route("/stats", methods=["GET"])
def stats():
    return jsonify(agente.stats_gerais())


# ──────────────────────────────────────────
#  Envio de mensagens por provedor
# ──────────────────────────────────────────
def _enviar_zapi(telefone: str, texto: str):
    import requests
    instance = os.getenv("ZAPI_INSTANCE_ID")
    token = os.getenv("ZAPI_TOKEN")
    if not instance or not token:
        print(f"📤 [ZAPI-MOCK] Para {telefone}: {texto[:60]}...")
        return
    url = f"https://api.z-api.io/instances/{instance}/token/{token}/send-text"
    requests.post(url, json={"phone": telefone, "message": texto}, timeout=10)


def _enviar_evolution(telefone: str, texto: str):
    import requests
    base_url = os.getenv("EVOLUTION_API_URL", "http://localhost:8080")
    api_key = os.getenv("EVOLUTION_API_KEY", "")
    instance = os.getenv("EVOLUTION_INSTANCE", "oficina")
    if not api_key:
        print(f"📤 [EVOLUTION-MOCK] Para {telefone}: {texto[:60]}...")
        return
    url = f"{base_url}/message/sendText/{instance}"
    headers = {"apikey": api_key}
    payload = {"number": telefone, "text": texto}
    requests.post(url, json=payload, headers=headers, timeout=10)


def _notificar_escalada(telefone: str, ultima_msg: str):
    """Notifica o dono da oficina quando há escalada para humano."""
    print(f"\n🚨 ESCALADA — Cliente {telefone}")
    print(f"   Última mensagem: {ultima_msg}")
    print(f"   Ação: Notificar responsável humano\n")
    # Aqui você pode adicionar: enviar e-mail, SMS, notificação push, etc.
