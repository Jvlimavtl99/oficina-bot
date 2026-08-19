"""
Agente IA da Oficina Mecânica
Gerencia conversas, detecta intenções e gera respostas via Claude.
"""

import os
import json
import re
from datetime import datetime
from typing import Any
from anthropic import Anthropic

# ──────────────────────────────────────────
#  Prompt do sistema
# ──────────────────────────────────────────
SYSTEM_PROMPT = """Você é o assistente virtual da {nome}, uma oficina mecânica de confiança.
Atenda sempre em português, com tom amigável, profissional e objetivo. Use emojis com moderação.

━━━━━ INFORMAÇÕES DA OFICINA ━━━━━
• Nome: {nome}
• Endereço: {endereco}
• Telefone: {telefone}
• WhatsApp: {telefone}
• Pix: {pix}
• Horário: Segunda a Sexta, 8h às 18h | Sábado, 8h às 13h

━━━━━ TABELA DE SERVIÇOS ━━━━━
| Serviço                       | A partir de |
|-------------------------------|-------------|
| Troca de óleo + filtros       | R$ 80       |
| Alinhamento                   | R$ 60       |
| Balanceamento (por eixo)      | R$ 40       |
| Troca de pastilha (por eixo)  | R$ 120      |
| Revisão completa              | R$ 350      |
| Correia dentada               | R$ 280      |
| Ar-condicionado (limpeza)     | R$ 150      |
| Suspensão (diagnóstico)       | R$ 0 (grátis)|

Obs: Valores são estimativas. Orçamento definitivo após avaliação.

━━━━━ FORMAS DE PAGAMENTO ━━━━━
Pix, cartão de crédito/débito (até 6x sem juros), dinheiro.

━━━━━ REGRAS DE ATENDIMENTO ━━━━━
1. AGENDAMENTO: Colete SEMPRE: nome completo, modelo/ano do veículo, serviço desejado e
   data/hora preferida. Ao confirmar, use o formato:
   "✅ Agendamento confirmado! [nome], [veículo], [serviço], [data/hora]."

2. STATUS DO VEÍCULO: Peça nome ou placa. Informe que verificará com a equipe e retornará
   em breve. Registre para acompanhamento.

3. DIAGNÓSTICO REMOTO: Ouça o problema, faça até 2 perguntas de diagnóstico e sugira
   possíveis causas. Sempre recomende trazer para avaliação presencial.

4. ESCALADA: Se o cliente estiver insatisfeito, problema for muito complexo ou ele pedir
   para falar com humano, diga: "Vou transferir para nosso técnico agora mesmo. 👨‍🔧"
   e termine com a tag [ESCALAR].

5. RESPOSTAS: Seja conciso (máx 5 linhas). Para listas de serviços, pode ser mais extenso.
   Nunca invente informações que não estão neste prompt.
"""

# ──────────────────────────────────────────
#  Detector de intenções
# ──────────────────────────────────────────
INTENCOES = {
    "saudacao": [
        r"^oi$", r"^olá$", r"^oi,", r"^bom dia", r"^boa tarde", r"^boa noite",
        r"^tudo bem", r"^oi tudo", r"^hello",
    ],
    "diagnostico": [
        r"barulho", r"vazando", r"fumando", r"defeito", r"quebrou",
        r"luz acend", r"freiando", r"vibra", r"estranha", r"ruído",
        r"não liga", r"superaquec",
    ],
    "status": [
        r"status", r"já está pronto", r"ficou pronto", r"andamento",
        r"quando fica", r"prazo", r"entrega", r"já pode buscar",
    ],
    "agendamento": [
        r"agend", r"marcar", r"reservar", r"hora livre",
        r"quero ir", r"posso ir", r"quando vocês", r"dia \d+",
    ],
    "orcamento": [
        r"preço", r"valor", r"custo", r"quanto", r"custa", r"orçamento",
        r"cobram", r"tabela", r"barato", r"caro",
    ],
    "informacoes": [
        r"horário", r"endereço", r"onde fica", r"como chegar", r"pix",
        r"pagamento", r"aceita", r"funciona", r"aberto", r"fecha",
    ],
}


def detectar_intencao(texto: str) -> str:
    texto_lower = texto.lower()
    for intencao, padroes in INTENCOES.items():
        for padrao in padroes:
            if re.search(padrao, texto_lower):
                return intencao
    return "geral"


def detectar_escalada(resposta: str) -> bool:
    return "[ESCALAR]" in resposta


# ──────────────────────────────────────────
#  Classe principal do agente
# ──────────────────────────────────────────
class OficinaBotAgent:
    def __init__(self):
        self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.sessoes: dict[str, dict[str, Any]] = {}  # telefone -> sessão

        # Configurações da oficina
        self.config = {
            "nome": os.getenv("OFICINA_NOME", "Oficina Mecânica"),
            "endereco": os.getenv("OFICINA_ENDERECO", "Rua das Oficinas, 123"),
            "telefone": os.getenv("OFICINA_TELEFONE", "(81) 3000-0000"),
            "pix": os.getenv("OFICINA_PIX", "oficina@email.com"),
        }

        self.system_prompt = SYSTEM_PROMPT.format(**self.config)
        print(f"✅ Agente iniciado — {self.config['nome']}")

    # ── Sessão ──────────────────────────────
    def _get_sessao(self, telefone: str) -> dict[str, Any]:
        if telefone not in self.sessoes:
            self.sessoes[telefone] = {
                "historico": [],
                "intencoes": [],
                "agendamentos": [],
                "inicio": datetime.now().isoformat(),
                "total_msgs": 0,
                "escalada": False,
            }
            print(f"🆕 Nova sessão: {telefone}")
        return self.sessoes[telefone]

    def _salvar_historico(self, sessao: dict[str, Any], role: str, content: str) -> None:
        sessao["historico"].append({"role": role, "content": content})
        # Janela deslizante: mantém últimas 20 mensagens para não explodir o contexto
        if len(sessao["historico"]) > 20:
            sessao["historico"] = sessao["historico"][-20:]

    # ── Extrai agendamento da resposta ──────
    def _extrair_agendamento(self, resposta: str, sessao: dict[str, Any]) -> None:
        if "agendamento confirmado" in resposta.lower():
            sessao["agendamentos"].append({
                "confirmado_em": datetime.now().isoformat(),
                "resumo": resposta[:200],
            })

    # ── Resposta principal ──────────────────
    def responder(self, telefone: str, mensagem: str) -> dict[str, Any]:
        sessao = self._get_sessao(telefone)
        sessao["total_msgs"] += 1

        # Detecta intenção
        intencao = detectar_intencao(mensagem)
        sessao["intencoes"].append(intencao)

        print(f"\n📨 [{telefone}] Mensagem #{sessao['total_msgs']}")
        print(f"   Texto   : {mensagem[:80]}")
        print(f"   Intenção: {intencao}")

        # Adiciona ao histórico
        self._salvar_historico(sessao, "user", mensagem)

        # Chama a API do Claude
        try:
            response = self.client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=1024,
                system=self.system_prompt,
                messages=sessao["historico"],
            )
            resposta = response.content[0].text

        except Exception as e:
            print(f"❌ Erro na API: {e}")
            resposta = (
                "Desculpe, estou com uma instabilidade técnica. 😕\n"
                f"Por favor, ligue para {self.config['telefone']} "
                "ou tente novamente em instantes."
            )

        # Salva resposta
        self._salvar_historico(sessao, "assistant", resposta)
        self._extrair_agendamento(resposta, sessao)

        escalada = detectar_escalada(resposta)
        if escalada:
            sessao["escalada"] = True
            resposta = resposta.replace("[ESCALAR]", "").strip()

        print(f"   Resposta: {resposta[:80]}...")
        if escalada:
            print(f"   ⚠️  ESCALADA PARA HUMANO")

        return {
            "resposta": resposta,
            "intencao": intencao,
            "escalada": escalada,
            "total_msgs": sessao["total_msgs"],
        }

    # ── Utilitários ─────────────────────────
    def resumo_sessao(self, telefone: str) -> dict[str, Any]:
        sessao = self._get_sessao(telefone)
        return {
            "telefone": telefone,
            "total_msgs": sessao["total_msgs"],
            "intencoes": sessao["intencoes"],
            "agendamentos": sessao["agendamentos"],
            "escalada": sessao["escalada"],
            "inicio": sessao["inicio"],
        }

    def encerrar_sessao(self, telefone: str) -> None:
        if telefone in self.sessoes:
            del self.sessoes[telefone]
            print(f"🗑️  Sessão encerrada: {telefone}")

    def stats_gerais(self) -> dict[str, int]:
        total_sessoes = len(self.sessoes)
        total_msgs = sum(s["total_msgs"] for s in self.sessoes.values())
        total_agend = sum(len(s["agendamentos"]) for s in self.sessoes.values())
        escaladas = sum(1 for s in self.sessoes.values() if s["escalada"])
        return {
            "sessoes_ativas": total_sessoes,
            "total_mensagens": total_msgs,
            "agendamentos": total_agend,
            "escaladas": escaladas,
        }
