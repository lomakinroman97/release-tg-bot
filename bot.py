import os
import json
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import logging

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Конфигурация
BOT_TOKEN = os.getenv('BOT_TOKEN', '8425270301:AAEmeTt9nYr_Z_wi6obaJBfnYDGzUbIU6Zs')
PIPELINE_SERVER_URL = os.getenv('PIPELINE_SERVER_URL', 'http://localhost:8080')
DEFAULT_REPOSITORY = os.getenv('DEFAULT_REPOSITORY', 'https://github.com/lomakinroman97/simpleAppDay15')
DEFAULT_BRANCH = os.getenv('DEFAULT_BRANCH', 'main')

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /start"""
    welcome_message = """🤖 **Бот триггерит пайплайн-сервер, который:**

1️⃣ **Собирает список новых коммитов**
2️⃣ **Применяет автоматическое семантическое версионирование** на основе анализа коммитов
3️⃣ **Формирует Release Notes** с помощью LLM YandexGpt-lite
4️⃣ **Создает и публикует GitHub Release** с автоматически сгенерированными релизными нотами и семантическим тегом версии

📋 **Доступные команды:**
• `/release` - Запустить пайплайн релиза
• `/status` - Проверить статус последнего релиза
• `/help` - Показать справку

🚀 **Нажмите кнопку ниже для запуска релиза:**"""

    keyboard = [
        [InlineKeyboardButton("🚀 Запустить релиз", callback_data="trigger_release")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(welcome_message, parse_mode='Markdown', reply_markup=reply_markup)

async def release(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /release"""
    await trigger_pipeline(update, context)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /help"""
    help_text = """📚 **Справка по командам:**

🚀 **/release** - Запускает пайплайн релиза для репозитория
📊 **/status** - Показывает статус последнего релиза
❓ **/help** - Показывает эту справку

🔧 **Техническая информация:**
• Сервер: `{server_url}`
• Репозиторий: `{repo}`
• Ветка: `{branch}`

💡 **Как это работает:**
1. Бот отправляет POST-запрос на пайплайн-сервер
2. Сервер анализирует коммиты и определяет версию
3. Генерирует Release Notes с помощью YandexGpt-lite
4. Создает GitHub Release с автоматическим тегированием""".format(
        server_url=PIPELINE_SERVER_URL,
        repo=DEFAULT_REPOSITORY,
        branch=DEFAULT_BRANCH
    )
    
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def trigger_pipeline(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Триггер пайплайна релиза"""
    try:
        # Отправляем запрос на пайплайн-сервер
        payload = {
            "repository": DEFAULT_REPOSITORY,
            "branch": DEFAULT_BRANCH
        }
        
        headers = {
            "Content-Type": "application/json"
        }
        
        logger.info(f"Отправляем запрос на {PIPELINE_SERVER_URL}/api/release/trigger/sync")
        logger.info(f"Payload: {json.dumps(payload, indent=2)}")
        
        response = requests.post(
            f"{PIPELINE_SERVER_URL}/api/release/trigger/sync",
            json=payload,
            headers=headers,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            await send_release_result(update, context, result)
        else:
            error_message = f"❌ **Ошибка сервера:** {response.status_code}\n\n📝 **Ответ:** {response.text}"
            await update.message.reply_text(error_message, parse_mode='Markdown')
            
    except requests.exceptions.RequestException as e:
        error_message = f"❌ **Ошибка соединения:** {str(e)}\n\n🔍 Проверьте, что пайплайн-сервер запущен и доступен по адресу: `{PIPELINE_SERVER_URL}`"
        await update.message.reply_text(error_message, parse_mode='Markdown')
    except Exception as e:
        error_message = f"❌ **Неожиданная ошибка:** {str(e)}"
        await update.message.reply_text(error_message, parse_mode='Markdown')
        logger.error(f"Ошибка при триггере пайплайна: {e}")

async def send_release_result(update: Update, context: ContextTypes.DEFAULT_TYPE, result: dict) -> None:
    """Отправляет результат релиза в красивом виде"""
    try:
        success = result.get('success', False)
        
        if success:
            version = result.get('version', 'N/A')
            message = result.get('message', 'Релиз успешно создан')
            pipeline_id = result.get('pipelineId', 'N/A')
            release_notes = result.get('releaseNotes', 'Release Notes не предоставлены')
            
            # Форматируем сообщение
            formatted_message = f"""🎉 **Релиз успешно создан!**

📋 **Версия:** `{version}`
🆔 **Pipeline ID:** `{pipeline_id}`
💬 **Сообщение:** {message}

📝 **Release Notes:**
{release_notes}

✅ **Статус:** Успешно завершено"""
            
        else:
            error_msg = result.get('message', 'Неизвестная ошибка')
            formatted_message = f"""❌ **Ошибка при создании релиза:**

💬 **Сообщение:** {error_msg}

🔍 Проверьте логи пайплайн-сервера для получения дополнительной информации."""
        
        await update.message.reply_text(formatted_message, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Ошибка при форматировании результата: {e}")
        await update.message.reply_text(f"❌ Ошибка при обработке ответа сервера: {str(e)}")

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик нажатий на кнопки"""
    query = update.callback_query
    await query.answer()
    
    if query.data == "trigger_release":
        await trigger_pipeline(update, context)

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /status"""
    status_message = """📊 **Статус системы:**

🟢 **Бот:** Активен
🌐 **Сервер:** `{server_url}`
📦 **Репозиторий:** `{repo}`
🌿 **Ветка:** `{branch}`

💡 Используйте команду `/release` для запуска нового релиза.""".format(
        server_url=PIPELINE_SERVER_URL,
        repo=DEFAULT_REPOSITORY,
        branch=DEFAULT_BRANCH
    )
    
    await update.message.reply_text(status_message, parse_mode='Markdown')

def main() -> None:
    """Основная функция запуска бота"""
    logger.info("Запуск телеграм бота...")
    
    # Создаем приложение
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Добавляем обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("release", release))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("status", status))
    
    # Добавляем обработчик кнопок
    application.add_handler(MessageHandler(filters.Regex("^🚀 Запустить релиз$"), trigger_pipeline))
    
    # Добавляем обработчик callback-запросов
    from telegram.ext import CallbackQueryHandler
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # Запускаем бота
    logger.info("Бот запущен и готов к работе!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
