"""
Terminal interativo para testar o bot sem precisar do WhatsApp.
Execute: python chat_cli.py
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

# Verifica chave antes de tudo
if not os.getenv("ANTHROPIC_API_KEY"):
    print("\n❌ ANTHROPIC_API_KEY não encontrada!")
    print("   Copie .env.example para .env e preencha sua chave.\n")
    sys.exit(1)

from core.agent import OficinaBotAgent

VERDE  = "\033[92m"
AZUL   = "\033[94m"
AMARELO= "\033[93m"
CINZA  = "\033[90m"
RESET  = "\033[0m"
NEGRITO= "\033[1m"

BANNER = f"""
{VERDE}{NEGRITO}╔══════════════════════════════════════════╗
║   🔧  IA Oficina — Terminal Interativo   ║
║      Teste o bot sem precisar do WA      ║
╚══════════════════════════════════════════╝{RESET}

{CINZA}Digite sua mensagem e pressione Enter.
Comandos especiais:
  /stats   — estatísticas da sessão
  /limpar  — reinicia a conversa
  /sair    — encerrar{RESET}
"""


def formatar_resposta(texto: str) -> str:
    linhas = texto.split("\n")
    formatadas = []
    for linha in linhas:
        formatadas.append(f"  {linha}")
    return "\n".join(formatadas)


def main():
    print(BANNER)

    agente = OficinaBotAgent()
    telefone = "cli_test_5581900000000"

    print(f"{VERDE}✅ Agente pronto! Pode começar a conversar.{RESET}\n")

    while True:
        try:
            entrada = input(f"{AZUL}{NEGRITO}Você: {RESET}").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{CINZA}Encerrando... Até logo! 👋{RESET}\n")
            break

        if not entrada:
            continue

        # Comandos especiais
        if entrada == "/sair":
            print(f"\n{CINZA}Até logo! 👋{RESET}\n")
            break

        if entrada == "/stats":
            resumo = agente.resumo_sessao(telefone)
            print(f"\n{AMARELO}━━━ Estatísticas da sessão ━━━")
            print(f"  Mensagens trocadas : {resumo['total_msgs']}")
            print(f"  Intenções detectadas: {', '.join(resumo['intencoes'][-5:]) or 'nenhuma'}")
            print(f"  Agendamentos       : {len(resumo['agendamentos'])}")
            print(f"  Escalada p/ humano : {'Sim ⚠️' if resumo['escalada'] else 'Não'}")
            print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━{RESET}\n")
            continue

        if entrada == "/limpar":
            agente.encerrar_sessao(telefone)
            print(f"{AMARELO}🗑️  Conversa reiniciada.{RESET}\n")
            continue

        # Processa mensagem
        print(f"{CINZA}  ⏳ Processando...{RESET}", end="\r")
        resultado = agente.responder(telefone, entrada)

        emoji = "🚨" if resultado["escalada"] else "🤖"
        print(f"\n{VERDE}{NEGRITO}{emoji} Bot ({resultado['intencao']}){RESET}:")
        print(f"{VERDE}{formatar_resposta(resultado['resposta'])}{RESET}")

        if resultado["escalada"]:
            print(f"\n  {AMARELO}⚠️  Esta conversa foi escalada para atendimento humano.{RESET}")

        print()


if __name__ == "__main__":
    main()
