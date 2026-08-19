# Guia: Rodando o bot com Docker

## Pré-requisitos
- ✅ Docker Desktop instalado
- ✅ Docker Desktop rodando (ícone da baleia 🐳 na barra de tarefas)
- ✅ Arquivo `.env` preenchido com `ANTHROPIC_API_KEY`

---

## Opção 1️⃣ : Docker Compose (Recomendado - Mais fácil)

Este projeto já vem com um arquivo `docker-compose.yml` pronto. Use assim:

### 1. Abra um novo Terminal PowerShell
```powershell
cd c:\Users\JV\OneDrive\Desktop\oficina_bot
```

### 2. Inicie o bot
```powershell
docker compose up -d --build
```

### 3. Verifique se está rodando
```powershell
docker-compose ps
```

Deve aparecer:
```
NAME              IMAGE             STATUS
oficina-bot       oficina_bot-bot   Up
```

### 4. Parar a API (quando precisar)
```powershell
docker-compose down
```

---

## Opção 2️⃣ : Comando Docker Direct (Manual)

Se preferir rodar sem docker-compose:

### 1. Abra um novo Terminal PowerShell

### 2. Rode o container
```powershell
docker run -d --name evolution-api -p 8080:8080 -e AUTHENTICATION_API_KEY=chave123 --restart always atendai/evolution-api:latest
```

### 3. Verifique se está rodando
```powershell
docker ps
```

Deve aparecer `evolution-api` na lista com status `Up`.

### 4. Parar a API
```powershell
docker stop evolution-api
docker rm evolution-api
```

---

## ✅ Testar se está funcionando

Abra um PowerShell e execute:

```powershell
Invoke-WebRequest -Uri http://localhost:8080/ -UseBasicParsing -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Content
```

Deve retornar algo como:
```json
{"status":"success","message":"Welcome to the Evolution API..."}
```

---

## Twilio WhatsApp

O webhook do Twilio está disponível no container em:

```text
POST /webhook/twilio
```

O Twilio precisa de uma URL HTTPS pública. Para testar localmente, instale e execute o
[ngrok](https://ngrok.com/) em outro terminal:

```powershell
ngrok http 5000
```

No console do Twilio, em **WhatsApp > Sandbox > When a message comes in**, configure:

```text
https://SUA-URL-NGROK.ngrok-free.app/webhook/twilio
```

Selecione o método `POST`. Depois de iniciar o container e conectar o Sandbox, envie
uma mensagem para o número do Sandbox. O bot responderá usando TwiML.

## 🔗 Próximos passos (Evolution API)

### 1. Criar instância (rode uma vez)
```powershell
$body = @{
    instanceName = "oficina"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8080/instance/create" `
  -Headers @{"apikey"="chave123";"Content-Type"="application/json"} `
  -Method Post `
  -Body $body `
  -UseBasicParsing | Select-Object -ExpandProperty Content
```

### 2. Obter QR Code
```powershell
Invoke-WebRequest -Uri "http://localhost:8080/instance/connect/oficina" `
  -Headers @{"apikey"="chave123"} `
  -UseBasicParsing | Select-Object -ExpandProperty Content
```

Pegue o campo `"base64"` e salve em um arquivo `.html` ou acesse direto em:
```
http://localhost:8080/instance/connect/oficina
```

### 3. Escanear QR Code
- Abra WhatsApp no seu celular
- Menu (⋮) → Aparelhos conectados → Conectar um aparelho
- Escaneie o QR Code

### 4. Configurar webhook (para seu bot receber mensagens)
```powershell
$body = @{
    url = "http://localhost:5000/webhook/evolution"
    events = @("messages.upsert")
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8080/webhook/set/oficina" `
  -Headers @{"apikey"="chave123";"Content-Type"="application/json"} `
  -Method Post `
  -Body $body `
  -UseBasicParsing | Select-Object -ExpandProperty Content
```

---

## 🆘 Troubleshooting

| Problema | Solução |
|----------|---------|
| "Docker não é reconhecido" | Reinicie o PowerShell ou verifique se Docker está instalado |
| "Evolution API não responde" | Verifique se `docker ps` mostra o container rodando |
| "Porta 8080 já está em uso" | `docker ps` para ver qual container está usando, depois `docker stop <id>` |
| "QR Code não aparece" | Aguarde 5-10 segundos e tente novamente a requisição |

---

## 📝 Configuração do .env (já vem preenchido)

```
EVOLUTION_API_URL=http://localhost:8080
EVOLUTION_API_KEY=chave123
EVOLUTION_INSTANCE=oficina
```

Se mudou a chave no `docker-compose.yml`, atualize aqui também!
