
import google.generativeai as genai

from telegram import (
    Update,
    ReplyKeyboardMarkup
)

from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    ConversationHandler,
    filters
)

# ==================================
# CONFIG
# ==================================

TELEGRAM_TOKEN = "your_token"
GEMINI_API_KEY = "your_api_key"

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")

STREAM, INTEREST, CAREER, DASHBOARD = range(4)

user_data_store = {}

stream_markup = ReplyKeyboardMarkup(
    [
        ["💻 CSE", "📡 ECE"],
        ["⚡ EEE", "🔧 MECH"],
        ["🏗 CIVIL", "🎨 OTHER"]
    ],
    resize_keyboard=True
)

interest_markup = ReplyKeyboardMarkup(
    [
        ["🤖 AI/ML", "🌐 Web Dev"],
        ["🔐 Cyber Security", "📊 Data Science"],
        ["☁️ Cloud", "📱 App Dev"]
    ],
    resize_keyboard=True
)

dashboard_markup = ReplyKeyboardMarkup(
    [
        ["🗺 Roadmap", "📚 Resources"],
        ["🚀 Projects", "💼 Internships"],
        ["🔙 Change Career"]
    ],
    resize_keyboard=True
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Hey Friend!\n\nI'm PathPilot AI 🚀\n\nLet's find your dream career.\n\nWhich stream are you from?",
        reply_markup=stream_markup
    )
    return STREAM

async def choose_stream(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_data_store[update.effective_user.id] = {"stream": update.message.text}
    await update.message.reply_text(
        "Awesome choice! 💪\n\nWhat excites you most?",
        reply_markup=interest_markup
    )
    return INTEREST

async def choose_interest(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    interest = update.message.text
    user_data_store[user_id]["interest"] = interest

    if "AI" in interest:
        careers = [["🤖 AI Engineer"], ["🧠 ML Engineer"], ["📈 Data Scientist"], ["💬 NLP Engineer"]]
    elif "WEB" in interest.upper():
        careers = [["🎨 Frontend Developer"], ["⚙ Backend Developer"], ["🌐 Full Stack Developer"]]
    elif "CYBER" in interest.upper():
        careers = [["🛡 Security Engineer"], ["👨‍💻 Ethical Hacker"], ["🚨 SOC Analyst"]]
    elif "DATA" in interest.upper():
        careers = [["📊 Data Analyst"], ["📈 Data Scientist"], ["📉 BI Developer"]]
    elif "CLOUD" in interest.upper():
        careers = [["☁ Cloud Engineer"], ["⚙ DevOps Engineer"], ["🏗 Solutions Architect"]]
    else:
        careers = [["🤖 Android Developer"], ["🦋 Flutter Developer"], ["⚛ React Native Developer"]]

    await update.message.reply_text(
        "Great choice 🚀\n\nPick a career:",
        reply_markup=ReplyKeyboardMarkup(careers, resize_keyboard=True)
    )
    return CAREER

async def choose_career(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_data_store[update.effective_user.id]["career"] = update.message.text

    await update.message.reply_text(
        f"🎯 {update.message.text}\n\nAwesome choice! 🚀\n\nChoose what you need:",
        reply_markup=dashboard_markup
    )
    return DASHBOARD

async def dashboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    choice = update.message.text

    if choice == "🔙 Change Career":
        await update.message.reply_text(
            "No worries 😎\n\nPick another interest:",
            reply_markup=interest_markup
        )
        return INTEREST

    career = user_data_store[user_id]["career"]

    prompts = {

    "🗺 Roadmap": f"""
Create roadmap for {career}

Format:

🗓 Month 1
• topic
• topic

🗓 Month 2
• topic
• topic

🗓 Month 3
• topic
• topic

🗓 Month 4
• topic
• topic

Keep each point under 4 words.
""",

    "📚 Resources": f"""
Best resources for {career}

Format:

🎥 YouTube
• name
• name

📚 Courses
• name
• name

💻 Practice
• name
• name

No explanations.
""",

    "🚀 Projects": f"""
Projects for {career}

Format:

🟢 Beginner
• project

🟡 Intermediate
• project

🔴 Advanced
• project

Project names only.
""",

    "💼 Internships": f"""
Internships for {career}

Format:

💼 Roles
• role
• role
• role

🛠 Learn First
• skill
• skill
• skill

No explanations.
"""
}

    if choice not in prompts:
        return DASHBOARD

    try:
        print("Clicked:", choice)
        response = model.generate_content(
    prompts[choice] +
    """

IMPORTANT:
Keep response under 120 words.

Maximum 8 bullet points.

No paragraphs.

No explanations.

No introductions.

Be extremely concise.
"""
)
        text = (
            response.text
            .replace("**", "")
            .replace("* ", "• ")
        )

        await update.message.reply_text(text, reply_markup=dashboard_markup)
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")

    return DASHBOARD

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 See you soon!")
    return ConversationHandler.END

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            STREAM: [MessageHandler(filters.TEXT & ~filters.COMMAND, choose_stream)],
            INTEREST: [MessageHandler(filters.TEXT & ~filters.COMMAND, choose_interest)],
            CAREER: [MessageHandler(filters.TEXT & ~filters.COMMAND, choose_career)],
            DASHBOARD: [MessageHandler(filters.TEXT & ~filters.COMMAND, dashboard)]
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )

    app.add_handler(conv_handler)

    print("🚀 PathPilot AI Running...")
    app.run_polling()

if __name__ == "__main__":
    main()
