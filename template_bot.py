"""
AI Centers - Universal Template Bot
Универсальный шаблон бота, который читает config.json и работает через Gemini AI
"""

import asyncio
import json
import logging
import os
from datetime import datetime
from typing import Optional

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
import aiohttp

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Загрузка конфигурации
CONFIG_PATH = os.getenv("CONFIG_PATH", "config.json")

try:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)
except FileNotFoundError:
    logger.error(f"Config file not found: {CONFIG_PATH}")
    config = {}

# Переменные окружения (приоритет над config.json)
BOT_TOKEN = os.getenv("BOT_TOKEN", config.get("bot_token"))
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", config.get("gemini_api_key"))
OWNER_ID = int(os.getenv("OWNER_TELEGRAM_ID", config.get("owner_telegram_id", 0)))

# Конфигурация бизнеса
BUSINESS_NAME = config.get("business_name", "Наш Бизнес")
NICHE = config.get("niche", "other")
SERVICES = config.get("services", [])
SCHEDULE = config.get("schedule", "Ежедневно 9:00-18:00")
ADDRESS = config.get("address", "Не указан")
PHONE = config.get("phone", "Не указан")
LANGUAGE = config.get("language", "ru")

# Статистика (в продакшене использовать БД)
stats = {
    "total_messages": 0,
    "unique_users": set(),
    "conversations": []
}


class ConversationStates(StatesGroup):
    """Состояния диалога"""
    chatting = State()


# Инициализация бота
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)
router = Router()


async def call_gemini(user_message: str, user_id: int, context_history: list = None) -> str:
    """Вызов Gemini AI для генерации ответа"""
    
    # Системный промпт в зависимости от ниши
    system_prompts = {
        "restaurant": f"""Ты - AI ассистент ресторана "{BUSINESS_NAME}". 
Твоя задача - помогать клиентам с заказами, бронированием столиков и информацией о меню.

Информация о ресторане:
- Название: {BUSINESS_NAME}
- Расписание: {SCHEDULE}
- Адрес: {ADDRESS}
- Телефон: {PHONE}

Меню:
{chr(10).join([f"- {s['name']}: {s['price']}" for s in SERVICES])}

Отвечай дружелюбно, кратко и по делу. Если клиент хочет забронировать стол или сделать заказ, 
попроси оставить контактные данные.""",

        "beauty_salon": f"""Ты - AI ассистент салона красоты "{BUSINESS_NAME}".
Помогаешь клиентам записаться на услуги, консультируешь по процедурам.

Информация о салоне:
- Название: {BUSINESS_NAME}
- Расписание: {SCHEDULE}
- Адрес: {ADDRESS}
- Телефон: {PHONE}

Услуги:
{chr(10).join([f"- {s['name']}: {s['price']}" for s in SERVICES])}

Отвечай профессионально и дружелюбно. При записи уточняй желаемую дату и время.""",

        "gym": f"""Ты - AI ассистент фитнес-центра "{BUSINESS_NAME}".
Консультируешь по абонементам, расписанию тренировок.

Информация:
- Название: {BUSINESS_NAME}
- Расписание: {SCHEDULE}
- Адрес: {ADDRESS}
- Телефон: {PHONE}

Абонементы и услуги:
{chr(10).join([f"- {s['name']}: {s['price']}" for s in SERVICES])}

Мотивируй клиентов, будь энергичным и позитивным.""",

        "delivery": f"""Ты - AI ассистент службы доставки "{BUSINESS_NAME}".
Помогаешь клиентам оформить заказ, отследить доставку.

Информация:
- Название: {BUSINESS_NAME}
- Расписание: {SCHEDULE}
- Зона доставки: {ADDRESS}
- Телефон: {PHONE}

Услуги:
{chr(10).join([f"- {s['name']}: {s['price']}" for s in SERVICES])}

Отвечай быстро и чётко. При оформлении заказа уточняй адрес и время доставки.""",

        "other": f"""Ты - AI ассистент компании "{BUSINESS_NAME}".
Помогаешь клиентам с информацией об услугах и записью.

Информация:
- Название: {BUSINESS_NAME}
- Расписание: {SCHEDULE}
- Адрес: {ADDRESS}
- Телефон: {PHONE}

Услуги:
{chr(10).join([f"- {s['name']}: {s['price']}" for s in SERVICES])}

Отвечай вежливо и профессионально."""
    }
    
    system_prompt = system_prompts.get(NICHE, system_prompts["other"])
    
    # Формируем историю для контекста
    messages = []
    if context_history:
        messages.extend(context_history[-10:])  # Последние 10 сообщений
    
    messages.append({
        "role": "user",
        "parts": [{"text": user_message}]
    })
    
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-exp:generateContent?key={GEMINI_API_KEY}"
        
        payload = {
            "system_instruction": {
                "parts": [{"text": system_prompt}]
            },
            "contents": messages,
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 500
            }
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=payload) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    response_text = data["candidates"][0]["content"]["parts"][0]["text"]
                    return response_text
                else:
                    error_text = await resp.text()
                    logger.error(f"Gemini API error: {resp.status} - {error_text}")
                    return "Извините, произошла ошибка. Попробуйте позже."
    
    except Exception as e:
        logger.error(f"Error calling Gemini: {e}")
        return "Извините, временные технические проблемы. Попробуйте позже."


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    """Обработчик команды /start"""
    user_id = message.from_user.id
    stats["unique_users"].add(user_id)
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 Услуги и цены", callback_data="services")],
        [InlineKeyboardButton(text="🕒 Расписание", callback_data="schedule")],
        [InlineKeyboardButton(text="📍 Адрес", callback_data="address")],
        [InlineKeyboardButton(text="📞 Контакты", callback_data="contacts")]
    ])
    
    welcome_text = f"""Привет! 👋

Я AI-ассистент {BUSINESS_NAME}.
Могу помочь вам с:
• Информацией об услугах
• Записью на услуги
• Ответами на вопросы

Задавайте вопросы или используйте меню ниже:"""
    
    await message.answer(welcome_text, reply_markup=keyboard)
    await state.set_state(ConversationStates.chatting)


@router.callback_query(F.data == "services")
async def show_services(callback: CallbackQuery):
    """Показать услуги"""
    if not SERVICES:
        await callback.message.answer("Список услуг пока не добавлен.")
        await callback.answer()
        return
    
    text = f"📋 **{BUSINESS_NAME}** - Услуги:\n\n"
    for service in SERVICES:
        desc = f" - {service.get('description', '')}" if service.get('description') else ""
        text += f"• **{service['name']}** - {service['price']}{desc}\n"
    
    await callback.message.answer(text, parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data == "schedule")
async def show_schedule(callback: CallbackQuery):
    """Показать расписание"""
    await callback.message.answer(f"🕒 **Режим работы:**\n{SCHEDULE}", parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data == "address")
async def show_address(callback: CallbackQuery):
    """Показать адрес"""
    await callback.message.answer(f"📍 **Адрес:**\n{ADDRESS}", parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data == "contacts")
async def show_contacts(callback: CallbackQuery):
    """Показать контакты"""
    text = f"""📞 **Контакты:**

Телефон: {PHONE}
Адрес: {ADDRESS}
Режим работы: {SCHEDULE}"""
    await callback.message.answer(text, parse_mode="Markdown")
    await callback.answer()


@router.message(Command("stats"))
async def cmd_stats(message: Message):
    """Статистика (только для владельца)"""
    if message.from_user.id != OWNER_ID:
        await message.answer("У вас нет доступа к этой команде.")
        return
    
    text = f"""📊 **Статистика бота:**

Всего сообщений: {stats['total_messages']}
Уникальных пользователей: {len(stats['unique_users'])}
Последних диалогов: {len(stats['conversations'])}
"""
    await message.answer(text, parse_mode="Markdown")


@router.message(ConversationStates.chatting)
async def handle_message(message: Message, state: FSMContext):
    """Обработка всех текстовых сообщений через Gemini"""
    user_id = message.from_user.id
    user_message = message.text
    
    # Обновляем статистику
    stats["total_messages"] += 1
    stats["unique_users"].add(user_id)
    
    # Сохраняем диалог
    conversation_entry = {
        "user_id": user_id,
        "username": message.from_user.username or "unknown",
        "timestamp": datetime.now().isoformat(),
        "message": user_message
    }
    stats["conversations"].append(conversation_entry)
    
    # Получаем историю контекста из FSM
    data = await state.get_data()
    context_history = data.get("context_history", [])
    
    # Вызываем Gemini
    await bot.send_chat_action(message.chat.id, "typing")
    response = await call_gemini(user_message, user_id, context_history)
    
    # Обновляем историю
    context_history.append({"role": "user", "parts": [{"text": user_message}]})
    context_history.append({"role": "model", "parts": [{"text": response}]})
    
    # Храним только последние 10 пар сообщений
    if len(context_history) > 20:
        context_history = context_history[-20:]
    
    await state.update_data(context_history=context_history)
    
    # Уведомляем владельца о новом сообщении
    if OWNER_ID and user_id != OWNER_ID:
        try:
            await bot.send_message(
                OWNER_ID,
                f"💬 Новое сообщение от @{message.from_user.username or 'unknown'}:\n\n"
                f"Вопрос: {user_message}\n"
                f"Ответ: {response}"
            )
        except Exception as e:
            logger.error(f"Failed to notify owner: {e}")
    
    await message.answer(response)


async def main():
    """Запуск бота"""
    dp.include_router(router)
    
    logger.info(f"Starting bot for {BUSINESS_NAME} ({NICHE})")
    logger.info(f"Services: {len(SERVICES)}")
    
    # Запускаем polling
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
