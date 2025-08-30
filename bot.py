import logging
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import os

API_TOKEN = os.getenv("API_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID")

if API_TOKEN is None or ADMIN_ID is None:
    raise ValueError("Не найдены переменные окружения: API_TOKEN или ADMIN_ID")

# Преобразуем ADMIN_ID в int
ADMIN_ID = int(ADMIN_ID)

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# временное хранилище выбранных услуг
user_orders = {}


# Главное меню
def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📂 Портфолио", callback_data="portfolio")],
        [InlineKeyboardButton(text="💼 Услуги", callback_data="services")],
        [InlineKeyboardButton(text="📝 Сделать заказ", callback_data="make_order")],
    ])


# Меню услуг для заказа
def order_services_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Аватарка — 150₽", callback_data="order_avatar")],
        [InlineKeyboardButton(text="Превью — 250₽", callback_data="order_preview")],
        [InlineKeyboardButton(text="Био страница — 400₽", callback_data="order_bio")],
        [InlineKeyboardButton(text="Оформление профиля — 500₽", callback_data="order_profile")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_menu")],
    ])

def just_back():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_menu")],
    ])

# Старт
@dp.message(Command("start"))
async def send_welcome(message: types.Message):
    await message.answer(
        "Привет! 👋 Я бот дизайн-студии lnsk6.\n\n"
        "Здесь можно посмотреть портфолио, узнать услуги и оформить заказ.",
        reply_markup=main_menu()
    )


# Обработчик кнопок
@dp.callback_query()
async def handle_buttons(callback: types.CallbackQuery):
    if callback.data == "portfolio":
        await callback.message.edit_text(
            "Наше портфолио: [клик](https://t.me/lnsku)",
            parse_mode="Markdown",
            reply_markup=main_menu()
        )
    elif callback.data == "services":
        await callback.message.edit_text(
            "✨ Наши услуги:\n"
            "1. Аватарка — 150₽ / 100 Telegram Stars\n"
            "2. Превью — 250₽ / 150 Telegram Stars\n"
            "3. Био страница — 400₽ / 300 Telegram Stars\n"
            "4. Оформление профиля Telegram — 500₽ / 400 Telegram Stars + Стоимость коллекционного подарка",
            reply_markup=main_menu()
        )
    elif callback.data == "make_order":
        await callback.message.edit_text(
            "Выбери услугу для заказа 👇",
            reply_markup=order_services_menu()
        )
    elif callback.data.startswith("order_"):
        service_map = {
            "order_avatar": "Аватарка — 150₽",
            "order_preview": "Превью — 250₽",
            "order_bio": "Био страница — 400₽",
            "order_profile": "Оформление профиля — 500₽"
        }
        user_orders[callback.from_user.id] = service_map.get(callback.data, "Неизвестная услуга")
        await callback.message.edit_text(
            f"Ты выбрал услугу: *{user_orders[callback.from_user.id]}*\n\n"
            "Теперь опиши техническое задание и прикрепи медиа (если нужно).",
            parse_mode="Markdown",
            reply_markup=just_back()
        )
    elif callback.data == "back_to_menu":
        await callback.message.edit_text(
            "Главное меню 👇",
            reply_markup=main_menu()
        )

    await callback.answer()


# Приём заказов
@dp.message()
async def process_order(message: types.Message):
    user = message.from_user
    service = user_orders.get(user.id, "Не выбрано")

    # если ничего не выбрано — просто игнорируем
    if service == "Не выбрано":
        return

    # Если есть фото
    if message.photo:
        file_id = message.photo[-1].file_id
        caption = (
            f"📩 Новый заказ!\n\n"
            f"👤 Пользователь: @{user.username} (ID: {user.id})\n"
            f"💼 Услуга: {service}"
        )
        await bot.send_photo(ADMIN_ID, photo=file_id, caption=caption)
        await message.answer("Спасибо за заказ с фото! 🙌 Дизайнер скоро напишет.")
        return

    # Если есть документ
    if message.document:
        file_id = message.document.file_id
        caption = (
            f"📩 Новый заказ!\n\n"
            f"👤 Пользователь: @{user.username} (ID: {user.id})\n"
            f"💼 Услуга: {service}"
        )
        await bot.send_document(ADMIN_ID, document=file_id, caption=caption)
        await message.answer("Спасибо за заказ с файлом! 🙌 Дизайнер скоро напишет.")
        return

    # Текстовый заказ
    if message.text:
        await bot.send_message(
            ADMIN_ID,
            f"📩 Новый заказ!\n\n"
            f"👤 Пользователь: @{user.username} (ID: {user.id})\n"
            f"💼 Услуга: {service}\n"
            f"📝 Текст заказа: {message.text}"
        )
        await message.answer("Спасибо за заказ! 🙌 Дизайнер скоро напишет.")


# Запуск
async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
