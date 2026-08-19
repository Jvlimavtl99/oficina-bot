"""
Simulador de WhatsApp — Testa o bot como se fosse um cliente WhatsApp real
Execute: python whatsapp_simulator.py
"""

import requests
import json
import sys

WEBHOOK_URL = "http://localhost:5000/webhook/evolution"
NUMERO_OFICINA = "558312345678"  # Simula um número de oficina
NUMERO_CLIENTE = "81984916746"   # Seu número (cliente)

VERDE  = "\033[92m"
AZUL   = "\033[94m"
AMARELO= "\033[93m"
CINZA  = "\033[90m"
RESET  = "\033[0m"
NEGRITO= "\033[1m"

BANNER = f"""
{VERDE}{NEGRITO}╔════════════════════════════════════════╗
║  📱 Simulador WhatsApp — Bot Teste    ║
║    Envia mensagens como se fossem     ║
║    do WhatsApp real                   ║
╚════════════════════════════════════════╝{RESET}

{CINZA}Digite uma mensagem e pressione Enter.
Sua mensagem será enviada para o bot como se fosse pelo WhatsApp.
{RESET}
"""

def enviar_mensagem_whatsapp(texto: str):
    """Simula uma mensagem vindo do WhatsApp via Evolution API"""
    
    payload = {
        "event": "messages.upsert",
        "data": {
            "message": {
                "conversation": texto  # Texto da mensagem
            },
            "key": {
                "remoteJid": f"{NUMERO_CLIENTE}@s.whatsapp.net",  # Quem enviou
                "fromMe": False  # Não foi eu quem enviou (é um cliente)
            }
        }
    }
    
    try:
        print(f"{CINZA}  ⏳ Enviando para o bot...{RESET}", end="\r")
        response = requests.post(WEBHOOK_URL, json=payload, timeout=5)
        
        if response.status_code == 200:
            resultado = response.json()
            resposta = resultado.get("resposta", "Sem resposta")
            intencao = resultado.get("intencao", "desconhecida")
            
            print(f"\n{VERDE}{NEGRITO}🤖 Bot ({intencao}){RESET}:")
            print(f"{VERDE}  {resposta}{RESET}")
            
            if resultado.get("escalada"):
                print(f"\n  {AMARELO}⚠️  Esta conversa foi escalada para atendimento humano.{RESET}")
        else:
            print(f"\n{AMARELO}⚠️  Erro {response.status_code}{RESET}: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print(f"\n{AMARELO}❌ Não consegui conectar ao bot em {WEBHOOK_URL}{RESET}")
        print(f"   Verifique se 'python server.py' está rodando em outro terminal.\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n{AMARELO}❌ Erro: {e}{RESET}\n")

def main():
    print(BANNER)
    print(f"{VERDE}✅ Conectado ao bot!{RESET}\n")
    
    while True:
        try:
            entrada = input(f"{AZUL}{NEGRITO}Você (WhatsApp): {RESET}").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{CINZA}Até logo! 👋{RESET}\n")
            break

        if not entrada:
            continue

        # Comandos especiais
        if entrada.lower() == "/sair":
            print(f"\n{CINZA}Até logo! 👋{RESET}\n")
            break

        if entrada.lower() == "/help":
            print(f"""{AMARELO}
Comandos:
  /sair   — Encerrar
  /help   — Mostrar ajuda
            
Digite uma mensagem normal para conversar com o bot.{RESET}
""")
            continue

        # Envia para o bot
        enviar_mensagem_whatsapp(entrada)
        print()

if __name__ == "__main__":
    main()
