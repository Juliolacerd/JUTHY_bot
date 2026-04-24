import os
import re
import time
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from dotenv import load_dotenv
import anthropic
from datetime import date, datetime
from zoneinfo import ZoneInfo

load_dotenv()

app = Flask(__name__)

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

USUARIOS = {
    "whatsapp:+558893666081": {
        "nome": "JULIO",
        "meta_kcal": 2100,
        "meta_ptn": 200,
        "meta_carb": 250,
        "meta_gord": 70,
    },
    "whatsapp:+558892051033": {
        "nome": "THAY",
        "meta_kcal": 1700,
        "meta_ptn": 120,
        "meta_carb": 200,
        "meta_gord": 55,
    },
}

user_data = {}

def get_today():
    return str(date.today())

def get_user_day(sender):
    today = get_today()
    if sender not in user_data:
        user_data[sender] = {}
    if today not in user_data[sender]:
        user_data[sender][today] = {
            "refeicoes": [],
            "total_kcal": 0,
            "total_ptn": 0,
            "total_carb": 0,
            "total_gord": 0,
        }
    return user_data[sender][today]

def get_info(sender):
    return USUARIOS.get(sender, {
        "nome": "Usuário",
        "meta_kcal": 2000,
        "meta_ptn": 150,
        "meta_carb": 250,
        "meta_gord": 65,
    })

def barra_progresso(atual, meta):
    pct = min(atual / meta, 1.0)
    blocos = int(pct * 10)
    barra = "█" * blocos + "░" * (10 - blocos)
    return f"{barra} {atual}/{meta}"

def status_meta(atual, meta):
    pct = (atual / meta) * 100
    if pct >= 100:
        return "✅"
    elif pct >= 75:
        return "🟡"
    else:
        return "🔴"

def ask_claude(food_text):
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": f"""Você é um assistente de contagem de macros nutricionais.
O usuário disse: "{food_text}"

Responda APENAS com:
1. Cada alimento identificado com os macros estimados
2. Uma linha de totais no formato EXATO abaixo

Use emojis. Exemplo de formato:
🍕 Pizza (2 fatias)
   Calorias: ~500 kcal | Proteína: ~22g | Carb: ~58g | Gordura: ~18g

🥤 Suco de laranja (200ml)
   Calorias: ~90 kcal | Proteína: ~1g | Carb: ~21g | Gordura: ~0g

━━━━━━━━━━━━
Total: ~590 kcal | Proteína: ~23g | Carb: ~79g | Gordura: ~18g

Se não entender o que é comida, diga gentilmente que não reconheceu o alimento.
IMPORTANTE: A linha de total DEVE seguir exatamente esse formato com | separando os valores."""
            }
        ]
    )
    return message.content[0].text

def extrair_macros(texto):
    kcal = ptn = carb = gord = 0
    for line in texto.split("\n"):
        if "total:" in line.lower():
            line_clean = line.replace(",", ".")
            nums = re.findall(r'\d+', line_clean)
            if len(nums) >= 4:
                kcal = int(nums[0])
                ptn  = int(nums[1])
                carb = int(nums[2])
                gord = int(nums[3])
            elif len(nums) >= 1:
                kcal = int(nums[0])
    print(f"DEBUG macros: kcal={kcal} ptn={ptn} carb={carb} gord={gord}")
    return kcal, ptn, carb, gord

@app.route("/webhook", methods=["POST"])
def webhook():
    incoming_msg = request.form.get("Body", "").strip()
    sender = request.form.get("From", "")
    print(f"DEBUG sender: '{sender}'")
    info = get_info(sender)
    nome = info["nome"]

    resp = MessagingResponse()
    msg = resp.message()
    day = get_user_day(sender)
    today = get_today()

    # Comando: resumo pessoal
    if incoming_msg.lower() in ["total", "resumo", "/total", "/resumo"]:
        n = len(day["refeicoes"])
        if n == 0:
            msg.body(f"📭 {nome}, você ainda não registrou nenhuma refeição hoje!")
        else:
            lista = "\n".join([f"  {i+1}. {r}" for i, r in enumerate(day["refeicoes"])])
            msg.body(
                f"📊 *Resumo de hoje — {nome}:*\n\n"
                f"{lista}\n\n"
                f"━━━━━━━━━━━━\n"
                f"🔥 Calorias: {barra_progresso(day['total_kcal'], info['meta_kcal'])} {status_meta(day['total_kcal'], info['meta_kcal'])}\n"
                f"💪 Proteína: {barra_progresso(day['total_ptn'], info['meta_ptn'])}g {status_meta(day['total_ptn'], info['meta_ptn'])}\n"
                f"🍞 Carb:     {barra_progresso(day['total_carb'], info['meta_carb'])}g {status_meta(day['total_carb'], info['meta_carb'])}\n"
                f"🥑 Gordura:  {barra_progresso(day['total_gord'], info['meta_gord'])}g {status_meta(day['total_gord'], info['meta_gord'])}\n\n"
                f"🍽️ Refeições: *{n}*"
            )
        return str(resp)

    # Comando: placar geral
    if incoming_msg.lower() in ["placar", "/placar"]:
        medals = ["🥇", "🥈", "🥉"]
        ranking = []
        for numero, info_user in USUARIOS.items():
            kcal = ptn = carb = gord = n = 0
            if numero in user_data and today in user_data[numero]:
                d = user_data[numero][today]
                kcal = d["total_kcal"]
                ptn  = d["total_ptn"]
                carb = d["total_carb"]
                gord = d["total_gord"]
                n    = len(d["refeicoes"])
            ranking.append((info_user["nome"], kcal, ptn, carb, gord, n, info_user))

        ranking.sort(key=lambda x: x[1], reverse=True)

        linhas = []
        for i, (nome_user, kcal, ptn, carb, gord, n, info_user) in enumerate(ranking):
            medal = medals[i] if i < len(medals) else "▪️"
            linhas.append(
                f"{medal} *{nome_user}* ({n} refeições)\n"
                f"   🔥 {kcal}/{info_user['meta_kcal']} kcal {status_meta(kcal, info_user['meta_kcal'])}\n"
                f"   💪 {ptn}/{info_user['meta_ptn']}g ptn {status_meta(ptn, info_user['meta_ptn'])}\n"
                f"   🍞 {carb}/{info_user['meta_carb']}g carb {status_meta(carb, info_user['meta_carb'])}\n"
                f"   🥑 {gord}/{info_user['meta_gord']}g gord {status_meta(gord, info_user['meta_gord'])}"
            )

        msg.body("🏆 *Placar de hoje:*\n\n" + "\n\n".join(linhas))
        return str(resp)

    # Comando: zerar
    if incoming_msg.lower() in ["reset", "zerar", "/reset"]:
        user_data[sender][today] = {
            "refeicoes": [], "total_kcal": 0,
            "total_ptn": 0, "total_carb": 0, "total_gord": 0
        }
        msg.body(f"🔄 {nome}, tudo zerado! Começando o dia do zero.")
        return str(resp)

    # Comando: ajuda
    if incoming_msg.lower() in ["ajuda", "help", "/ajuda"]:
        msg.body(
            "🤖 *Comandos disponíveis:*\n\n"
            "📝 Qualquer alimento → calcula os macros\n"
            "📊 *resumo* → seu resumo do dia\n"
            "🏆 *placar* → placar geral de hoje\n"
            "🔄 *reset* → zera seu dia\n"
            "❓ *ajuda* → mostra este menu"
        )
        return str(resp)

    # Calcular macros
    inicio = time.time()
    claude_response = ask_claude(incoming_msg)
    print(f"DEBUG tempo: {time.time() - inicio:.2f}s")
    print(f"DEBUG resposta: '{claude_response[:100]}'")
    kcal, ptn, carb, gord = extrair_macros(claude_response)

    if kcal > 0:
        hora = datetime.now(ZoneInfo("America/Fortaleza")).strftime("%H:%M")
        day["refeicoes"].append(f"{incoming_msg} (~{kcal} kcal | {ptn}g ptn) às {hora}")
        day["total_kcal"] += kcal
        day["total_ptn"]  += ptn
        day["total_carb"] += carb
        day["total_gord"] += gord
        n = len(day["refeicoes"])
        claude_response = f"👤 *{nome}*\n\n" + claude_response
        claude_response += f"\n\n🍽️ Refeição #{n} registrada hoje!"

    msg.body(claude_response)
    return str(resp)

if __name__ == "__main__":
    app.run(debug=True, port=5000)