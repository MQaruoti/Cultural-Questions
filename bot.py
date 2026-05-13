import logging
import random
import nest_asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import os

# --- CONFIGURATION ---
TOKEN = os.getenv("BOT_TOKEN")
nest_asyncio.apply()
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# --- QUESTIONS DATABASE ---
QUESTIONS = [
    {"q": "18. ما اسم أول جامعة أُنشئت في الأردن؟", "options": ["جامعة اليرموك", "جامعة مؤتة", "الجامعة الأردنية", "الجامعة الهاشمية"], "correct": 2},
    {"q": "19. أي مدينة أردنية اشتهرت بالفسيفساء البيزنطية؟", "options": ["السلط", "مادبا", "الكرك", "جرش"], "correct": 1},
    {"q": "20. ما اسم الصحراء الأردنية التي صُورت فيها أفلام عالمية؟", "options": ["بادية حماد", "وادي رم", "صحراء الجفر", "الأزرق"], "correct": 1},
    {"q": "21. في أي مدينة يقع مقام النبي شعيب حسب الروايات الشعبية؟", "options": ["مادبا", "عجلون", "السلط", "الطفيلة"], "correct": 2},
    {"q": "22. أي محافظة تُعرف بمدينة الورود؟", "options": ["معان", "عمّان", "الطفيلة", "العقبة"], "correct": 0},
    {"q": "23. بماذا يُعرف وادي رم أيضاً؟", "options": ["وادي الشمس", "وادي القمر", "وادي الصمت", "وادي النجوم"], "correct": 1},
    {"q": "24. ما هي المحافظة التي تلقب بـ 'ثغر الأردن الباسم'؟", "options": ["معان", "العقبة", "الطفيلة", "إربد"], "correct": 1},
    {"q": "25. أي نهر يشكّل جزءًا من الحدود الغربية للأردن؟", "options": ["نهر اليرموك", "نهر الأردن", "نهر الزرقاء", "نهر الفرات"], "correct": 1},
    {"q": "26. ما هي الجبال السبعة التي قامت عليها مدينة عمان تاريخياً؟", "options": ["القلعة، نيبو، اللويبدة، الحسين، الجوفة، التاج، الأشرفية", "القلعة، عمّان، اللويبدة، الحسين، الجوفة، التاج، الأشرفية", "القلعة، عمّان، رم، الحسين، الجوفة، التاج، الأشرفية", "عجلون، عمان، اللويبدة، الحسين، الجوفة، التاج، الأشرفية"], "correct": 1},
    {"q": "27. ما اسم البادية التي تتواجد في منطقة المفرق وتتصل مع السعودية والعراق وسوريا؟", "options": ["البادية الوسطى", "بادية حماد", "البادية الجنوبية", "وادي السرحان"], "correct": 1},
    {"q": "28. ما اسم الشلال الوحيد في الأردن القريب من منطقة أثرية؟", "options": ["شلالات حمامات معين", "شلال وادي موجب", "شلالات وادي الشتاء", "شلالات برقش"], "correct": 0},
    {"q": "29. ما اسم المتحف الأردني الذي يحتضن أقدم تمثال بشري في العالم؟", "options": ["متحف التراث الأردني", "المتحف الأثري الأردني - عمّان", "متحف صرح الشهيد", "متحف الحياة الشعبية"], "correct": 1},
    {"q": "30. ما اسم أول مطار مدني دولي في الأردن؟", "options": ["مطار الملكة علياء", "مطار الملك حسين", "مطار ماركا", "مطار الجفر"], "correct": 2},
    {"q": "31. ما اسم القصر الأموي الذي يقع قرب الأزرق في البادية الأردنية؟", "options": ["قصر المشتى", "قصر الحلابات", "قصر الخرانه", "قصر عمرة"], "correct": 3},
    {"q": "32. ما اسم أكبر سد في الأردن؟", "options": ["سد الوحدة", "سد الملك طلال", "سد الكرامة", "سد وادي العرب"], "correct": 0}
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_name = update.effective_user.first_name
    await update.message.reply_text(
        f"مرحباً بك {user_name} في مسابقة ثقافة الأردنّ 🇯🇴\n\n"
        "اضغط /quiz للبدء باختبار معلوماتك!"
    )

async def send_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Pick a random question from the entire list
    random_idx = random.randint(0, len(QUESTIONS) - 1)
    q_data = QUESTIONS[random_idx]
    
    context.user_data['current_q_idx'] = random_idx

    # Create buttons for options
    keyboard = [[InlineKeyboardButton(opt, callback_data=f"ans_{i}")] for i, opt in enumerate(q_data['options'])]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    text = f"سؤال الجغرافيا:\n\n{q_data['q']}"
    
    # If called from a button, edit the message; if from /quiz, send new
    if update.callback_query:
        await update.callback_query.edit_message_text(text=text, reply_markup=reply_markup)
    else:
        await update.message.reply_text(text, reply_markup=reply_markup)

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data.startswith("ans_"):
        selected = int(data.replace("ans_", ""))
        q_idx = context.user_data.get('current_q_idx')
        
        correct = QUESTIONS[q_idx]['correct']
        
        if selected == correct:
            result_text = "✅ إجابة صحيحة! أحسنت."
        else:
            ans_text = QUESTIONS[q_idx]['options'][correct]
            result_text = f"❌ إجابة خاطئة.\nالصحيح هو: {ans_text}"

        # Show result and button for next question
        keyboard = [[InlineKeyboardButton("سؤال آخر 🔄", callback_data="next_question")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            text=f"السؤال: {QUESTIONS[q_idx]['q']}\n\n{result_text}",
            reply_markup=reply_markup
        )

    elif data == "next_question":
        await send_question(update, context)

def main():
    app = Application.builder().token(TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("quiz", send_question))
    app.add_handler(CallbackQueryHandler(handle_callback))
    
    print("البوت يعمل الآن... جرب إرسال /quiz")
    app.run_polling(close_loop=False)

if __name__ == '__main__':
    main()
