# 🥗 JUTHY — Bot de Calorias no WhatsApp

Bot de WhatsApp que calcula calorias e macros nutricionais usando IA, com placar e metas individuais para dois usuários.

## 💡 Ideia
Projeto pessoal criado para acompanhar a alimentação do casal no dia a dia diretamente pelo WhatsApp, sem precisar de app externo.

## 🔧 Tecnologias
- **Python + Flask** — backend e servidor webhook
- **Twilio** — integração com WhatsApp
- **Claude (Anthropic)** — IA para calcular os macros
- **AWS EC2** — hospedagem em nuvem 24/7
- **systemd** — serviço que mantém o bot rodando automaticamente

## ⚙️ Como funciona
WhatsApp → Twilio → Flask (AWS EC2) → Claude IA → Resposta no WhatsApp

## 🚀 Funcionalidades
- 📝 Envia qualquer alimento e recebe calorias + proteína + carb + gordura
- 📊 `resumo` — resumo do dia com barras de progresso
- 🏆 `placar` — placar geral do casal
- 🔄 `reset` — zera o dia
- ❓ `ajuda` — menu de comandos

## 🎯 Metas individuais
Cada usuário tem metas configuradas de calorias e macros. O bot rastreia o progresso ao longo do dia e exibe o status em tempo real.

## 📦 Instalação

### Pré-requisitos
- Python 3.11+
- Conta na Twilio
- Chave de API da Anthropic
- Servidor Linux (AWS EC2 ou similar)

### Passos
```bash
git clone https://github.com/seuusuario/juthy.git
cd juthy
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Preencha o .env com suas chaves
python3 app.py
```

## 📚 O que aprendi
- Integração de APIs REST
- Deploy em nuvem com AWS EC2
- Acesso remoto via SSH
- Linux e comandos de terminal
- Configuração de serviço com systemd
- Boas práticas de segurança com variáveis de ambiente

## ⚠️ Aviso
Nunca suba o arquivo `.env` com suas chaves reais. Use o `.env.example` como referência.