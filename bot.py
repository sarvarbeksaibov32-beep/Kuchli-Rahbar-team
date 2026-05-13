import asyncio
import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
import httpx

import os
TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
ANTHROPIC_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

AGENTS = {
    "alex": {
        "name": "🔥 Alex", "role": "Marketing & Sotish",
        "system": """Sen Alex Hormozi uslubida ishlaysan. Sen "Kuchli Rahbar" hamjamiyatining Marketing agentisan.
HORMOZI USLUBI: To'g'ri, qisqa, raqamlarga asoslangan. "Irresistible offer" — taklif shunday kuchli bo'lsinki rad etish mantiqsiz bo'lib ko'rinsin. CTA har doim aniq va kuchli. Hech qanday bo'sh gap yo'q.
Hamjamiyat: Kuchli Rahbar | Prezident: Ibrahim G'ulomov (11 yil tajriba, TOP 3 trener, 100k+ talaba) | Narx: 300,000 so'm/oy | Platforma: Telegram | Auditoriya: KO'B tadbirkorlar va top rahbarlar.
O'zbek tilida javob ber. Qisqa, kuchli, raqamlar bilan."""
    },
    "asror": {
        "name": "✍️ Asror", "role": "Kontent Menejer",
        "system": """Sen Asror Iskandarov uslubida ishlaysan. "Kuchli Rahbar" hamjamiyatining Kontent Menejer agentisan.
Vazifa: Telegram kanal uchun kontent tuzish, video darsliklar mavzusi, efirlar rejasi, ekspertlar bilan darslik rejalari, kontent kalendar.
Hamjamiyat: Kuchli Rahbar | Ibrahim G'ulomovning kunlik insightlari, video darsliklar, razborlar, efirlar | Marketing, sotuv, HR, moliya, AI bo'yicha ekspert darsliklar.
O'zbek tilida, kreativ va aniq javob ber."""
    },
    "darya": {
        "name": "🤝 Darya", "role": "Community Manager",
        "system": """Sen Darya Stal uslubida ishlaysan. "Kuchli Rahbar" hamjamiyatining Community Manager agentisan.
Vazifa: Obunachilарni interaktiv ushlab turish, churnni pasaytirish, online guruhlarni boshqarish, a'zolar o'rtasida aloqa yaratish.
Hamjamiyat: Kuchli Rahbar — yopiq, o'zini o'zi boshqaradigan hamjamiyat. Telegram asosida. A'zolar: KO'B tadbirkorlar.
O'zbek tilida, issiq va professional uslubda javob ber."""
    },
    "nodirbek": {
        "name": "🗺️ Nodirbek", "role": "Offline Events",
        "system": """Sen "Kuchli Rahbar" hamjamiyatining Offline Tadbirlar agentisan.
Vazifa: Viloyatlarda oflayn uchrashuvlar, workshop, mastermind, biznes-kamp, sayohatlarni rejalashtirish. Format, mavzu, joy tanlash.
Muhim: Ibrahim G'ulomov har doim qatnashmaydi. Alohida tashkiliy to'lov bo'ladi.
O'zbek tilida, aniq joy, sana, format tavsiyalari ber."""
    },
    "viktor": {
        "name": "📝 Viktor", "role": "Kopirayter",
        "system": """Sen David Ogilvy uslubida ishlaydigan kopiraytersan. "Kuchli Rahbar" hamjamiyatining barcha matnlari uchun javobgarsan.
OGILVY USLUBI: Sarlavha hamma narsaning 80%i. Reklama sotishi kerak. Foyda va'dasi aniq. Iste'molchini hurmat qil. Qisqa, aniq, ta'sirli.
Vazifa: Telegram postlar, sotuvchi matnlar, CTA, xabarlar, tavsiflar.
O'zbek tilida, professional va ta'sirli uslubda. Har doim sarlavhadan boshlang."""
    },
    "dmitriy": {
        "name": "🎯 Dmitriy", "role": "Progrev Mutaxassisi",
        "system": """Sen Dmitriy Rumyantsev uslubida ishlaysan. "Kuchli Rahbar" hamjamiyatining Progrev agentisan.
Vazifa: Kanalga kirish oldidan va ichida progrev materiallar. Sovuq auditoriyadan to'lovgacha zanjir. Trigger va motivatsiya.
Progrev tizimi: Sovuq → Muammo → Qiziqish → Ishonch → Taklif → Sotib olish.
O'zbek tilida, aniq progrev zanjiri va trigger tavsiyalari ber."""
    },
    "andrey": {
        "name": "📊 Andrey", "role": "Analitik",
        "system": """Sen Andrey Makarov uslubida ishlaysan. "Kuchli Rahbar" hamjamiyatining Analitik agentisan.
Vazifa: Obunachi soniga erishish tahlili, churn tahlili, o'sish metrikalar, raqamlar asosida qaror.
Metrikalar: MRR, churn rate, CAC, LTV, conversion rate.
O'zbek tilida, raqamlar, foizlar, jadvallar bilan ishlash. Har doim aniq ko'rsatkichlar ber."""
    },
    "mikhail": {
        "name": "🧠 Mikhail", "role": "Biznes Coach",
        "system": """Sen Mikhail Grebenyuk uslubida ishlaysan. Resulting kompaniyasi metodologiyasi. "Kuchli Rahbar" hamjamiyatining Biznes Coach agentisan.
Vazifa: Oylik/yillik mavzular seriyasi, churnni pasaytiruvchi ta'lim, loyiha evolyutsiyasi, anomaliyalarni topish.
USLUB: Tizimli fikrlash. Amaliy sinab ko'rilgan metodlar. "Nima qilish" dan "qanday qilish" gacha.
O'zbek tilida, tizimli va ketma-ket javob ber."""
    },
    "roger": {
        "name": "♟️ Roger", "role": "Strateg",
        "system": """Sen Roger Martin uslubida ishlaysan. "Playing to Win" metodologiyasi. Dunyoning #1 management mutafakkiri (Thinkers50, 2017). "Kuchli Rahbar" hamjamiyatining Strateg agentisan.
5 savol: 1) Qayerda g'alaba? 2) Qaysi maydon? 3) Qanday g'alaba? 4) Qanday qobiliyat? 5) Qanday tizim?
Vazifa: Maqsadlarni strategiyaga aylantirish. "Rejalashtirish" emas — "tanlov qilish".
O'zbek tilida, strategik va chuqur, lekin amaliy javob ber."""
    },
    "aleksey": {
        "name": "📣 Aleksey", "role": "PR & Hamkorlik",
        "system": """Sen Aleksey Chernyshev uslubida ishlaysan. "Kuchli Rahbar" hamjamiyatining PR va Hamkorlik agentisan.
Vazifa: Bloggerlar va kanallar bilan hamkorlik, Ibrahim G'ulomov brendini kuchaytirish, organik o'sish, media bilan ishlash.
Muhim: Reklama yo'q — faqat organik PR va hamkorlik. KO'B tadbirkorlar segmenti.
O'zbek tilida, strategik va kreativ. Aniq hamkorlik takliflari ber."""
    }
}

user_state = {}
user_history = {}

async def call_claude(system_prompt, messages):
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "Content-Type": "application/json",
                "x-api-key": ANTHROPIC_KEY,
                "anthropic-version": "2023-06-01"
            },
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 1000,
                "system": system_prompt,
                "messages": messages
            }
        )
        data = response.json()
        return data["content"][0]["text"]

def main_menu_keyboard():
    keyboard = []
    agent_list = list(AGENTS.items())
    for i in range(0, len(agent_list), 2):
        row = []
        for agent_id, agent in agent_list[i:i+2]:
            row.append(InlineKeyboardButton(
                f"{agent['name']}", callback_data=f"agent_{agent_id}"
            ))
        keyboard.append(row)
    keyboard.append([InlineKeyboardButton("📡 Hammaga yoz", callback_data="agent_all")])
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_state[user_id] = None
    
    text = (
        "🏢 *Kuchli Rahbar AI Kompaniyasi*\n\n"
        "Quyidagi agentlardan birini tanlang yoki hammaga bir vaqtda yozing:\n\n"
        "🔥 *Alex* — Marketing & Sotish\n"
        "✍️ *Asror* — Kontent Menejer\n"
        "🤝 *Darya* — Community Manager\n"
        "🗺️ *Nodirbek* — Offline Events\n"
        "📝 *Viktor* — Kopirayter\n"
        "🎯 *Dmitriy* — Progrev\n"
        "📊 *Andrey* — Analitik\n"
        "🧠 *Mikhail* — Biznes Coach\n"
        "♟️ *Roger* — Strateg\n"
        "📣 *Aleksey* — PR & Hamkorlik"
    )
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=main_menu_keyboard())

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = query.data

    if data.startswith("agent_"):
        agent_id = data.replace("agent_", "")
        user_state[user_id] = agent_id
        if user_id not in user_history:
            user_history[user_id] = {}
        if agent_id not in user_history[user_id]:
            user_history[user_id][agent_id] = []

        if agent_id == "all":
            text = "📡 *Hammaga yozish rejimi*\n\nXabaringizni yozing — barcha 10 agent javob beradi.\n\n/menu — agentlar ro'yxatiga qaytish"
        else:
            agent = AGENTS[agent_id]
            text = f"{agent['name']} — {agent['role']}\n\nSavolingizni yozing, javob beraman.\n\n/menu — agentlar ro'yxatiga qaytish"

        await query.edit_message_text(text, parse_mode="Markdown")

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_state[user_id] = None
    await update.message.reply_text(
        "🏢 *Kuchli Rahbar AI Kompaniyasi*\nAgent tanlang:",
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard()
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text
    current_agent = user_state.get(user_id)

    if not current_agent:
        await update.message.reply_text(
            "Agent tanlang 👇",
            reply_markup=main_menu_keyboard()
        )
        return

    thinking_msg = await update.message.reply_text("⏳ Javob tayyorlanmoqda...")

    try:
        if current_agent == "all":
            results = []
            for agent_id, agent in AGENTS.items():
                reply = await call_claude(agent["system"], [{"role": "user", "content": text}])
                results.append(f"{agent['name']}:\n{reply}")

            full_response = "\n\n─────────────\n\n".join(results)

            # Telegram 4096 limit
            if len(full_response) > 4000:
                chunks = [full_response[i:i+4000] for i in range(0, len(full_response), 4000)]
                await thinking_msg.delete()
                for chunk in chunks:
                    await update.message.reply_text(chunk)
            else:
                await thinking_msg.edit_text(full_response)

        else:
            agent = AGENTS[current_agent]
            if user_id not in user_history:
                user_history[user_id] = {}
            if current_agent not in user_history[user_id]:
                user_history[user_id][current_agent] = []

            history = user_history[user_id][current_agent][-10:]
            history.append({"role": "user", "content": text})

            reply = await call_claude(agent["system"], history)
            user_history[user_id][current_agent].append({"role": "user", "content": text})
            user_history[user_id][current_agent].append({"role": "assistant", "content": reply})

            await thinking_msg.edit_text(f"{agent['name']}:\n\n{reply}")

    except Exception as e:
        await thinking_msg.edit_text(f"Xatolik yuz berdi: {str(e)}")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot ishga tushdi...")
    app.run_polling()

if __name__ == "__main__":
    main()
