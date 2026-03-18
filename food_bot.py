import logging
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

# ===================== НАСТРОЙКИ =====================
BOT_TOKEN = "8761931777:AAGc0bJZkY1gOhOTPOs5WYVURfJba8RnZ68"  # <-- вставь токен от @BotFather

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# ===================== ДАННЫЕ =====================

FOOD_DATA = {
    "fastfood": {
        "emoji": "🌯",
        "label": "Фастфуд",
        "budget_low": [
            {"name": "Шаурма классическая", "price": 800, "where": "Любая шаурмечная"},
            {"name": "Самса + чай", "price": 500, "where": "Столовая / тандыр"},
            {"name": "Хот-дог + напиток", "price": 700, "where": "Фастфуд"},
            {"name": "Беляш + айран", "price": 600, "where": "Рынок / столовая"},
        ],
        "budget_mid": [
            {"name": "Шаурма XL + картошка фри", "price": 2200, "where": "Шаурма-кафе"},
            {"name": "Бургер + кола + картошка", "price": 2800, "where": "Бургерная"},
            {"name": "Пицца 30см (1 чел)", "price": 3500, "where": "Пиццерия"},
            {"name": "2 шаурмы + напиток", "price": 2000, "where": "Шаурмечная"},
        ],
        "budget_high": [
            {"name": "Комбо-сет в KFC / Burger King", "price": 4500, "where": "KFC / Burger King"},
            {"name": "Пицца Маргарита + напиток", "price": 5500, "where": "Domino's / местная пиццерия"},
            {"name": "Роллы-сет (8 шт) + мисо-суп", "price": 6000, "where": "Суши-бар"},
            {"name": "Бургер премиум + луковые кольца + шейк", "price": 5000, "where": "Бургерная"},
        ],
    },
    "homefood": {
        "emoji": "🍲",
        "label": "Домашняя кухня",
        "budget_low": [
            {"name": "Лагман + хлеб", "price": 1200, "where": "Столовая"},
            {"name": "Манты (6 шт)", "price": 900, "where": "Мантышная"},
            {"name": "Плов + салат", "price": 1000, "where": "Столовая"},
            {"name": "Борщ + хлеб + компот", "price": 800, "where": "Рабочая столовая"},
        ],
        "budget_mid": [
            {"name": "Лагман + самса + чай", "price": 2000, "where": "Кафе казахской кухни"},
            {"name": "Бешбармак маленькая порция", "price": 3000, "where": "Казахское кафе"},
            {"name": "Манты + лагман + напиток", "price": 2500, "where": "Кафе"},
            {"name": "Плов + салат + чай", "price": 1800, "where": "Столовая"},
        ],
        "budget_high": [
            {"name": "Бешбармак полная порция + чай", "price": 4500, "where": "Ресторан казахской кухни"},
            {"name": "Казы + плов + напиток", "price": 5000, "where": "Казахский ресторан"},
            {"name": "Шашлык (3 шампура) + лепёшка + салат", "price": 5500, "where": "Мангал-кафе"},
            {"name": "Димсамы + лагман + зелёный чай", "price": 4800, "where": "Азиатское кафе"},
        ],
    },
    "sweet": {
        "emoji": "🍰",
        "label": "Сладкое & кофе",
        "budget_low": [
            {"name": "Пончики (3 шт) + чай", "price": 600, "where": "Пончиковая / кафе"},
            {"name": "Эклер + кофе", "price": 900, "where": "Кофейня"},
            {"name": "Самса сладкая + чай", "price": 500, "where": "Пекарня"},
            {"name": "Блинчики с начинкой", "price": 800, "where": "Блинная"},
        ],
        "budget_mid": [
            {"name": "Кусок торта + латте", "price": 2500, "where": "Кондитерская"},
            {"name": "Вафли + шарики мороженого + какао", "price": 2800, "where": "Десертное кафе"},
            {"name": "Чизкейк + капучино", "price": 2200, "where": "Кофейня"},
            {"name": "Блины со сгущёнкой + чай", "price": 1800, "where": "Блинная"},
        ],
        "budget_high": [
            {"name": "Кофе + 2 десерта + вафли", "price": 5000, "where": "Кондитерская / кафе"},
            {"name": "Бельгийские вафли + шарики + напиток", "price": 4500, "where": "Десертный ресторан"},
            {"name": "Торт + кофе + сок", "price": 4800, "where": "Кондитерская"},
            {"name": "Маффин + круассан + латте", "price": 4000, "where": "Кофейня"},
        ],
    },
}

ALL_RANDOM_FOOD = [
    "🌯 Шаурма с говядиной",
    "🍜 Лагман с домашней лапшой",
    "🥟 Манты со сметаной",
    "🍔 Двойной бургер",
    "🍕 Пицца Пепперони",
    "🍱 Суши-сет",
    "🥘 Плов узбекский",
    "🥙 Шаурма с сыром",
    "🍲 Бешбармак",
    "🧆 Самса с мясом",
    "🍩 Пончики с глазурью",
    "🧁 Чизкейк Нью-Йорк",
    "🍦 Мороженое с вафлями",
    "☕ Капучино + круассан",
    "🥗 Цезарь + сок",
]

# ===================== ХЕЛПЕРЫ =====================

def get_budget_tier(amount: int) -> str:
    if amount <= 1500:
        return "budget_low", "💸 До 1 500 тг"
    elif amount <= 4000:
        return "budget_mid", "💰 1 500 – 4 000 тг"
    else:
        return "budget_high", "💎 4 000+ тг"


def get_economy_tips(amount: int) -> list[str]:
    tips = []
    if amount >= 2000:
        tips.append("🧾 Возьми только основное блюдо — без напитка сэкономишь ~400–600 тг")
    if amount >= 3000:
        tips.append("⏰ Заходи на обеды (12:00–15:00) — многие кафе дают скидку 10–20%")
    if amount >= 1000:
        tips.append("🏪 Рынок / столовая = вкусно и дёшево, часто дешевле кафе в 2 раза")
    tips.append("📱 Проверь Kaspi.kz — кэшбэк в ресторанах иногда до 10%")
    return tips


def build_food_reply(amount: int, category_key: str, economy_mode: bool = False) -> str:
    tier_key, tier_label = get_budget_tier(amount)
    category = FOOD_DATA[category_key]
    options = category[tier_key]

    # Выбираем 3 случайных варианта
    picks = random.sample(options, min(3, len(options)))

    lines = [
        f"💵 Твой бюджет: *{amount:,} тг*",
        f"📊 Категория: {tier_label}",
        f"🍽 Тип: {category['emoji']} {category['label']}",
        "",
        "━━━━━━━━━━━━━━━━━━━━",
        "🔥 *Что можно заказать:*",
        "",
    ]

    for i, item in enumerate(picks, 1):
        lines.append(f"{i}. *{item['name']}* — ~{item['price']:,} тг")
        lines.append(f"   📍 Где: {item['where']}")
        lines.append("")

    remaining = amount - picks[0]["price"]
    if remaining > 0:
        lines.append(f"💡 После заказа останется: ~*{remaining:,} тг*")
    lines.append("━━━━━━━━━━━━━━━━━━━━")

    if economy_mode:
        lines.append("")
        lines.append("🤑 *Режим экономии — советы:*")
        for tip in get_economy_tips(amount):
            lines.append(f"• {tip}")

    return "\n".join(lines)


def category_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton("🌯 Фастфуд", callback_data="cat_fastfood"),
            InlineKeyboardButton("🍲 Домашняя еда", callback_data="cat_homefood"),
        ],
        [
            InlineKeyboardButton("🍰 Сладкое & кофе", callback_data="cat_sweet"),
        ],
        [
            InlineKeyboardButton("🤑 Режим экономии", callback_data="cat_economy"),
            InlineKeyboardButton("🎲 Удивить меня!", callback_data="cat_random"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


# ===================== ХЭНДЛЕРЫ =====================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "👋 Привет! Я бот *«Где поесть за мои деньги»* 🍽\n\n"
        "Просто напиши мне свой бюджет в тенге, например:\n"
        "• `1000`\n"
        "• `3500`\n"
        "• `7000`\n\n"
        "И я скажу что и где можно поесть! 🔥\n\n"
        "Команды:\n"
        "/start — начать заново\n"
        "/randomfood — случайное блюдо 🎲\n"
        "/help — помощь"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "📖 *Как пользоваться ботом:*\n\n"
        "1️⃣ Напиши сумму в тенге (только цифры)\n"
        "2️⃣ Выбери категорию еды\n"
        "3️⃣ Получи варианты куда пойти!\n\n"
        "🎲 /randomfood — выдаст случайное блюдо дня\n"
        "🤑 Кнопка *«Режим экономии»* — покажет как растянуть бюджет"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


async def random_food(update: Update, context: ContextTypes.DEFAULT_TYPE):
    dish = random.choice(ALL_RANDOM_FOOD)
    text = (
        f"🎲 *Блюдо дня:*\n\n"
        f"{dish}\n\n"
        f"_Попробуй сегодня что-то новое!_ 😄\n\n"
        f"Напиши свой бюджет чтобы найти где это заказать 👇"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


async def handle_budget(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().replace(" ", "").replace(",", "")

    # Убираем "тг", "тенге" и т.п.
    for suffix in ["тг", "тенге", "₸", "т"]:
        text = text.replace(suffix, "")

    try:
        amount = int(text)
    except ValueError:
        await update.message.reply_text(
            "🤔 Не понял... Напиши просто число, например: `2500`",
            parse_mode="Markdown",
        )
        return

    if amount < 300:
        await update.message.reply_text(
            "😅 На *{:,} тг* даже воды не купишь...\nПопробуй от 500 тг!".format(amount),
            parse_mode="Markdown",
        )
        return

    if amount > 50000:
        await update.message.reply_text(
            "🤑 Богато живёшь! На *{:,} тг* можно накрыть стол на всех!\n"
            "Напиши реальный бюджет 😄".format(amount),
            parse_mode="Markdown",
        )
        return

    # Сохраняем бюджет в контексте
    context.user_data["budget"] = amount

    tier_key, tier_label = get_budget_tier(amount)
    await update.message.reply_text(
        f"💵 Бюджет *{amount:,} тг* — {tier_label}\n\nВыбери категорию еды 👇",
        parse_mode="Markdown",
        reply_markup=category_keyboard(),
    )


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data
    amount = context.user_data.get("budget")

    if not amount:
        await query.edit_message_text(
            "⚠️ Сначала напиши свой бюджет! Например: `3000`",
            parse_mode="Markdown",
        )
        return

    if data == "cat_random":
        dish = random.choice(ALL_RANDOM_FOOD)
        text = (
            f"🎲 *Случайный выбор для {amount:,} тг:*\n\n"
            f"{dish}\n\n"
            f"_Жизнь слишком коротка чтобы есть одно и то же!_ 😄"
        )
        await query.edit_message_text(text, parse_mode="Markdown")
        return

    economy_mode = data == "cat_economy"
    if economy_mode:
        cat_key = "fastfood"  # по умолчанию для экономии
    else:
        cat_key = data.replace("cat_", "")

    reply = build_food_reply(amount, cat_key, economy_mode=economy_mode)

    # Кнопка "Показать ещё"
    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🔄 Ещё варианты", callback_data=data),
            InlineKeyboardButton("🏠 Начать заново", callback_data="restart"),
        ]
    ])

    await query.edit_message_text(reply, parse_mode="Markdown", reply_markup=keyboard)


async def handle_restart_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query.data == "restart":
        await query.answer()
        context.user_data.clear()
        await query.edit_message_text(
            "🏠 Напиши новый бюджет в тенге, например: `2500`",
            parse_mode="Markdown",
        )


# ===================== MAIN =====================

def main():
    import asyncio

    async def run():
        app = Application.builder().token(BOT_TOKEN).build()

        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("help", help_command))
        app.add_handler(CommandHandler("randomfood", random_food))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_budget))
        app.add_handler(CallbackQueryHandler(handle_restart_callback, pattern="^restart$"))
        app.add_handler(CallbackQueryHandler(handle_callback))

        print("🤖 Бот запущен! Нажми Ctrl+C чтобы остановить.")
        async with app:
            await app.initialize()
            await app.start()
            await app.updater.start_polling(allowed_updates=Update.ALL_TYPES)
            await asyncio.Event().wait()

    asyncio.run(run())

if __name__ == "__main__":
    main()
