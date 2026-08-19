# 🔧 IA Oficina Mecânica — Bot WhatsApp

Agente de IA em Python para automatizar o atendimento via WhatsApp da sua oficina mecânica.

---

## Estrutura do projeto

```
oficina_bot/
├── core/
│   └── agent.py          # Cérebro do bot (IA + lógica de sessão)
├── api/
│   └── webhook.py        # Servidor Flask para receber mensagens
├── chat_cli.py           # Terminal interativo para testes
├── server.py             # Entrypoint do servidor
├── requirements.txt
├── .env.example
└── README.md
```

---

## Instalação

```bash
# 1. Clone ou descompacte o projeto
cd oficina_bot

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Configure as variáveis de ambiente
cp .env.example .env
# Edite o .env com sua chave Anthropic e configurações da oficina
```

---

## Testar no terminal (sem WhatsApp)

```bash
python chat_cli.py
```

Comandos disponíveis dentro do chat:
- `/stats` — ver estatísticas da conversa
- `/limpar` — reiniciar a sessão
- `/sair` — encerrar

---

## Rodar o servidor webhook

```bash
python server.py
```

O servidor sobe em `http://0.0.0.0:5000`.

### Testar via curl

```bash
curl -X POST http://localhost:5000/testar \
  -H "Content-Type: application/json" \
  -d '{"telefone": "5581999999999", "mensagem": "Oi, quero agendar uma revisão"}'
```

---

## Conectar ao WhatsApp

### Opção 1 — Zapi.io (mais fácil, R$ 97/mês)

1. Crie conta em https://z-api.io
2. Crie uma instância e escaneie o QR Code com seu WhatsApp
3. Preencha no `.env`:
   ```
   ZAPI_INSTANCE_ID=sua_instancia
   ZAPI_TOKEN=seu_token
   ```
4. Configure o webhook da Zapi apontando para:
   `https://SEU_SERVIDOR/webhook/zapi`

### Opção 2 — Evolution API (gratuito, self-hosted)

```bash
# Instalar com Docker
docker run -d \
  -p 8080:8080 \
  -e AUTHENTICATION_API_KEY=sua_chave \
  --name evolution-api \
  atendai/evolution-api:latest
```

Preencha no `.env`:
```
EVOLUTION_API_URL=http://localhost:8080
EVOLUTION_API_KEY=sua_chave
EVOLUTION_INSTANCE=oficina
```

Webhook: `https://SEU_SERVIDOR/webhook/evolution`

### Opção 3 — Twilio (oficial Meta, paga por mensagem)

1. Crie conta em https://twilio.com
2. Ative o WhatsApp Sandbox
3. Preencha no `.env`:
   ```
   TWILIO_ACCOUNT_SID=ACxxxxxxx
   TWILIO_AUTH_TOKEN=xxxxxxx
   TWILIO_WHATSAPP_FROM=whatsapp:+14155238886
   ```
4. Webhook: `https://SEU_SERVIDOR/webhook/twilio`

---

## Expor para internet (desenvolvimento)

Se estiver rodando localmente, use o ngrok para expor o servidor:

```bash
# Instalar ngrok: https://ngrok.com/download
ngrok http 5000
# Copie a URL https://xxxx.ngrok.io e use como base dos webhooks
```

---

## Personalizar a oficina

Edite o `.env`:

```env
OFICINA_NOME=Oficina do João
OFICINA_TELEFONE=(81) 99999-9999
OFICINA_ENDERECO=Rua Exemplo, 100 - Recife/PE
OFICINA_PIX=joao@oficina.com
```

Para editar serviços, preços ou regras de atendimento, edite o `SYSTEM_PROMPT` em `core/agent.py`.

---

## Rotas da API

| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/` | Health check + stats |
| POST | `/testar` | Testar sem WhatsApp |
| GET | `/stats` | Estatísticas gerais |
| GET | `/sessao/<telefone>` | Resumo de uma sessão |
| POST | `/webhook/zapi` | Webhook Zapi.io |
| POST | `/webhook/evolution` | Webhook Evolution API |
| POST | `/webhook/twilio` | Webhook Twilio |
