"""
Bot WhatsApp sem Docker — Funciona localmente sem Evolution API
Execute: python run_whatsapp.py
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

# Verifica chave
if not os.getenv("ANTHROPIC_API_KEY"):
    print("\n⚠️  Usando chave de teste para demonstração\n")
    os.environ["ANTHROPIC_API_KEY"] = "sk-ant-test-key"

sys.path.insert(0, os.path.dirname(__file__))

from core.agent import OficinaBotAgent

VERDE  = "\033[92m"
AZUL   = "\033[94m"
AMARELO= "\033[93m"
CINZA  = "\033[90m"
RESET  = "\033[0m"
NEGRITO= "\033[1m"

NUMERO_CLIENTE = "81984916746"

BANNER = f"""
{VERDE}{NEGRITO}╔════════════════════════════════════════╗
║  📱 Bot WhatsApp — Seu Número Real    ║
║  {NUMERO_CLIENTE}               ║
╚════════════════════════════════════════╝{RESET}

{CINZA}Digite mensagens como se fosse WhatsApp.
Seu bot vai responder em tempo real!{RESET}
"""

def main():
    print(BANNER)

    agente = OficinaBotAgent()
    
    print(f"{VERDE}✅ Bot pronto para conversar!{RESET}\n")

    while True:
        try:
            entrada = input(f"{AZUL}{NEGRITO}Você: {RESET}").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{CINZA}Até logo! 👋{RESET}\n")
            break

        if not entrada:
            continue

        if entrada.lower() == "/sair":
            print(f"\n{CINZA}Até logo! 👋{RESET}\n")
            break

        if entrada.lower() == "/stats":
            resumo = agente.resumo_sessao(NUMERO_CLIENTE)
            print(f"\n{AMARELO}━━━ Estatísticas ━━━")
            print(f"  Mensagens: {resumo['total_msgs']}")
            print(f"  Intenções: {', '.join(resumo['intencoes'][-5:]) or 'nenhuma'}")
            print(f"  Agendamentos: {len(resumo['agendamentos'])}")
            print(f"━━━━━━━━━━━━━━━━━━{RESET}\n")
            continue

        # Processa mensagem
        print(f"{CINZA}  ⏳ Processando...{RESET}", end="\r")
        resultado = agente.responder(NUMERO_CLIENTE, entrada)

        emoji = "🚨" if resultado["escalada"] else "🤖"
        print(f"\n{VERDE}{NEGRITO}{emoji} Bot{RESET}:")
        print(f"{VERDE}{resultado['resposta']}{RESET}")

        if resultado["escalada"]:
            print(f"\n  {AMARELO}⚠️  Escalada para humano{RESET}")

        print()

if __name__ == "__main__":
    main()
