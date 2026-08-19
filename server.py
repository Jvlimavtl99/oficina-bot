"""
Ponto de entrada do servidor webhook.
Execute: python server.py
"""

import os
import sys
from dotenv import load_dotenv  # pyright: ignore[reportUnknownVariableType]

load_dotenv()

if not os.getenv("ANTHROPIC_API_KEY"):
    print("\n⚠️  ANTHROPIC_API_KEY não encontrada — usando chave de teste!")
    print("   Para usar IA real, configure a chave no .env\n")
    os.environ["ANTHROPIC_API_KEY"] = "sk-ant-test-key"

# Adiciona raiz ao path para importar 'core'
sys.path.insert(0, os.path.dirname(__file__))

from api.webhook import app  # pyright: ignore[reportUnknownVariableType]

if __name__ == "__main__":
    port = int(os.getenv("WEBHOOK_PORT", 5000))
    print(f"""
╔══════════════════════════════════════════╗
║   🔧  IA Oficina — Servidor Webhook      ║
╚══════════════════════════════════════════╝

  Rodando em : http://0.0.0.0:{port}
  Health     : GET  /
  testa     : POST /testar
  Stats      : GET  /stats

  Webhooks WhatsApp:
    Zapi.io    → POST /webhook/zapi
    Evolution  → POST /webhook/evolution
    Twilio     → POST /webhook/twilio

  Pressione Ctrl+C para parar.
""")
    app.run(host="0.0.0.0", port=port, debug=False)
