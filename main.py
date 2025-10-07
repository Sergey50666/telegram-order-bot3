import asyncio
import json
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command
from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove
)

# === 🔑 ТВОЙ ТОКЕН ===
API_TOKEN = "7648078907:AAEWnPEN0YqLwAvdw1frqT9DtHZphpK6MCU"
ADMIN_ID = 639686579  # 🔧 заміни на свій Telegram ID

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# === 📦 Завантажуємо прайс ===
with open("data/prices.json", "r", encoding="utf-8") as f:
    prices = json.load(f)

# === 📋 Меню ===
main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📅 Записатись на вільну дату")],
        [KeyboardButton(text="💸 Прайс")]
    ],
    resize_keyboard=True
)

# === 🧰 Види робіт ===
work_types = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🔌 Заміна проводки")],
        [KeyboardButton(text="💡 Монтаж нової проводки")],
        [KeyboardButton(text="⚡ Вирішення проблем з електрикою")],
        [KeyboardButton(text="✏️ Інше (напишіть самостійно)")]
    ],
    resize_keyboard=True
)

# === Зберігаємо тимчасові дані користувачів ===
user_data = {}


# === /start ===
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "Привіт! 👋\nЯ допоможу записатись на електромонтажні роботи.\n"
        "Оберіть дію нижче 👇",
        reply_markup=main_menu
    )


# === ПРАЙС ===
@dp.message(F.text == "💸 Прайс")
async def show_price(message: types.Message):
    text = "💡 *Прайс на роботи:*\n\n"
    for i, (name, price) in enumerate(prices.items(), start=1):
        text += f"{i}. {name} — {price}\n"
    await message.answer(text, parse_mode="Markdown")


# === ЗАПИС НА ДАТУ ===
@dp.message(F.text == "📅 Записатись на вільну дату")
async def ask_date(message: types.Message):
    await message.answer("📅 Вкажіть дату, коли вам зручно (наприклад: 10 жовтня).", reply_markup=ReplyKeyboardRemove())
    user_data[message.from_user.id] = {"step": "waiting_date"}


# === Отримання дати ===
@dp.message(F.text, F.text.regexp(r"\d"))
async def handle_date(message: types.Message):
    user_id = message.from_user.id
    if user_id in user_data and user_data[user_id].get("step") == "waiting_date":
        user_data[user_id]["date"] = message.text
        user_data[user_id]["step"] = "waiting_work_type"
        await message.answer(
            "✅ Дякую! Тепер виберіть, що саме потрібно зробити:",
            reply_markup=work_types
        )


# === Вибір типу роботи ===
@dp.message(F.text.in_([
    "🔌 Заміна проводки",
    "💡 Монтаж нової проводки",
    "⚡ Вирішення проблем з електрикою",
    "✏️ Інше (напишіть самостійно)"
]))
async def select_work(message: types.Message):
    user_id = message.from_user.id
    if user_id not in user_data:
        return

    if message.text == "✏️ Інше (напишіть самостійно)":
        user_data[user_id]["step"] = "waiting_custom_text"
        await message.answer("📝 Напишіть, який саме вид робіт вас цікавить:")
    else:
        user_data[user_id]["work"] = message.text
        await confirm_order(message)


# === Введення власного типу роботи ===
@dp.message(F.text)
async def handle_custom_work(message: types.Message):
    user_id = message.from_user.id
    if user_id in user_data and user_data[user_id].get("step") == "waiting_custom_text":
        user_data[user_id]["work"] = message.text
        await confirm_order(message)


# === Завершення заявки ===
async def confirm_order(message: types.Message):
    user_id = message.from_user.id
    data = user_data[user_id]
    username = message.from_user.username or "Без нікнейму"

    # Відповідь користувачу
    await message.answer(
        "✅ Дякуємо за запис!\nНаш майстер звʼяжеться з вами для уточнення деталей.",
        reply_markup=main_menu
    )

    # Повідомлення адміну
    admin_text = (
        f"📩 *Нове замовлення:*\n\n"
        f"👤 @{username}\n"
        f"📅 Дата: {data.get('date')}\n"
        f"🧰 Вид робіт: {data.get('work')}"
    )

    await bot.send_message(ADMIN_ID, admin_text, parse_mode="Markdown")

    # Очищення даних
    del user_data[user_id]


# === Запуск ===
async def main():
    print("🤖 Бот запущено!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
