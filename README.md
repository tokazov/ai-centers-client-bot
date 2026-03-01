# AI Centers - Client Bot Template

Универсальный Telegram-бот для бизнеса с AI ассистентом на базе Google Gemini.

## Возможности

- 🤖 Умный AI-ассистент, адаптированный под вашу нишу
- 📋 Автоматические ответы на вопросы клиентов
- 🔔 Уведомления владельцу о новых сообщениях
- 📊 Базовая статистика использования
- ⚙️ Простая настройка через config.json

## Поддерживаемые ниши

- `restaurant` - рестораны и кафе
- `beauty_salon` - салоны красоты
- `gym` - фитнес-центры и спортзалы
- `delivery` - службы доставки
- `other` - универсальный бизнес

## Быстрый старт

### 1. Настройка конфигурации

Скопируйте один из примеров конфигурации:

```bash
cp config_examples/restaurant_config.json config.json
```

Отредактируйте `config.json`:

```json
{
  "business_name": "Ваш Бизнес",
  "niche": "restaurant",
  "services": [...],
  "schedule": "10:00-22:00",
  "address": "Ваш адрес",
  "phone": "+995...",
  "bot_token": "токен от @BotFather",
  "gemini_api_key": "ключ от Google AI Studio",
  "owner_telegram_id": ваш_telegram_id,
  "language": "ru"
}
```

### 2. Локальный запуск

```bash
pip install -r requirements.txt
python template_bot.py
```

### 3. Деплой на Railway

#### Через переменные окружения (рекомендуется)

1. Создайте новый проект на [Railway](https://railway.app)
2. Подключите этот GitHub репозиторий
3. Добавьте переменные окружения:
   - `BOT_TOKEN` - токен бота от @BotFather
   - `GEMINI_API_KEY` - API ключ от Google AI Studio
   - `OWNER_TELEGRAM_ID` - ваш Telegram ID
   - `CONFIG_PATH` - (опционально) путь к config.json
4. Railway автоматически задеплоит бот

#### Через config.json

1. Загрузите ваш настроенный `config.json` в репозиторий
2. Railway задеплоит бот с настройками из файла

## Получение необходимых ключей

### Telegram Bot Token

1. Найдите [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте `/newbot`
3. Следуйте инструкциям
4. Скопируйте полученный токен

### Gemini API Key

1. Перейдите на [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Создайте новый API ключ
3. Скопируйте ключ

### Ваш Telegram ID

1. Найдите [@userinfobot](https://t.me/userinfobot) в Telegram
2. Отправьте `/start`
3. Скопируйте ваш ID

## Команды бота

- `/start` - начать работу с ботом
- `/stats` - статистика (только для владельца)

## Структура config.json

```json
{
  "business_name": "string",        // Название бизнеса
  "niche": "restaurant|beauty_salon|gym|delivery|other",
  "services": [                      // Список услуг/товаров
    {
      "name": "string",
      "price": "string",
      "description": "string"
    }
  ],
  "schedule": "string",              // Режим работы
  "address": "string",               // Адрес
  "phone": "string",                 // Телефон
  "bot_token": "string",             // Токен бота
  "gemini_api_key": "string",        // API ключ Gemini
  "owner_telegram_id": number,       // ID владельца
  "language": "ru|en"                // Язык
}
```

## Примеры конфигураций

В папке `config_examples/` найдёте готовые примеры для:
- Ресторана
- Салона красоты
- Службы доставки

## Технические детали

- **Framework**: aiogram 3.x
- **AI Model**: Google Gemini 2.0 Flash
- **Deployment**: Railway / Docker
- **Python**: 3.11+

## Поддержка

Если у вас возникли вопросы по настройке или использованию бота, свяжитесь с нами через [@ai_centers_support_bot](https://t.me/ai_centers_support_bot)

## Лицензия

Этот бот разработан командой AI Centers для клиентов платформы.
