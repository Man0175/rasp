"""
Telegram бот для мониторинга электричества и управления системой
"""
import logging
from datetime import datetime
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
from config import TELEGRAM_BOT_TOKEN, ADMIN_IDS, ENABLE_NOTIFICATIONS, ALLOWED_TERMINAL_COMMANDS
from power_monitor import PowerMonitor
from database import PowerDatabase
from predictor import PowerPredictor
from system_utils import SystemUtils

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Инициализация модулей
power_monitor = PowerMonitor()
db = PowerDatabase()
predictor = PowerPredictor()
system_utils = SystemUtils()


def is_admin(user_id: int) -> bool:
    """Проверить, является ли пользователь администратором"""
    return len(ADMIN_IDS) == 0 or user_id in ADMIN_IDS


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user_id = update.effective_user.id
    username = update.effective_user.username or "Пользователь"
    
    welcome_message = f"""
👋 Привет, {username}!

Я бот для мониторинга электричества на Raspberry Pi.

📋 *Доступные команды:*
/start - Начать работу
/status - Текущий статус электричества
/stats - Статистика отключений
/forecast - Прогноз отключений
/speedtest - Проверить скорость интернета
/system - Информация о системе
/terminal - Управление через терминал
/help - Справка

Используйте /help для подробной информации.
"""
    
    await update.message.reply_text(welcome_message, parse_mode='Markdown')


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    help_text = """
📖 *Справка по командам:*

/start - Начать работу с ботом
/status - Показать текущий статус электричества и время работы системы
/stats [дни] - Показать статистику отключений (по умолчанию 30 дней)
/forecast [дни] - Показать прогноз отключений на основе статистики
/speedtest - Запустить проверку скорости интернета
/system - Показать информацию о системе (CPU, память, диск, температура)
/terminal - Войти в режим терминала (только для администраторов)
/help - Показать эту справку

*Примеры:*
/stats 7 - Статистика за последние 7 дней
/forecast 60 - Прогноз на основе данных за 60 дней
"""
    
    await update.message.reply_text(help_text, parse_mode='Markdown')


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /status"""
    status_info = power_monitor.get_current_status()
    uptime = status_info['uptime_seconds']
    
    # Форматируем время работы
    hours = int(uptime // 3600)
    minutes = int((uptime % 3600) // 60)
    seconds = int(uptime % 60)
    
    message = "⚡ *Статус электричества*\n\n"
    message += f"✅ Электричество включено\n"
    message += f"⏱️ Время работы системы: {hours}ч {minutes}м {seconds}с\n"
    
    if status_info['boot_time']:
        boot_time = status_info['boot_time']
        message += f"🕐 Время последней загрузки: {boot_time.strftime('%d.%m.%Y %H:%M:%S')}\n"
    
    # Последнее отключение
    last_off = db.get_last_power_off()
    if last_off:
        try:
            last_off_time = datetime.fromisoformat(last_off['event_time'].replace('Z', '+00:00'))
            message += f"\n📉 Последнее отключение: {last_off_time.strftime('%d.%m.%Y %H:%M:%S')}\n"
        except (ValueError, AttributeError):
            message += f"\n📉 Последнее отключение: {last_off['event_time']}\n"
    
    await update.message.reply_text(message, parse_mode='Markdown')


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /stats"""
    # Парсим количество дней из аргументов
    days = 30
    if context.args and len(context.args) > 0:
        try:
            days = int(context.args[0])
            if days < 1 or days > 365:
                days = 30
        except:
            days = 30
    
    stats_data = db.get_statistics(days=days)
    
    message = f"📊 *Статистика отключений за {days} дней*\n\n"
    
    if stats_data['total_outages'] == 0:
        message += "✅ Отключений не зафиксировано за этот период!"
    else:
        message += f"📉 Всего отключений: {stats_data['total_outages']}\n"
        
        if stats_data['avg_duration_seconds'] > 0:
            avg_dur = predictor.format_duration(stats_data['avg_duration_seconds'])
            min_dur = predictor.format_duration(stats_data['min_duration_seconds'])
            max_dur = predictor.format_duration(stats_data['max_duration_seconds'])
            
            message += f"\n⏱️ *Длительность:*\n"
            message += f"• Средняя: {avg_dur}\n"
            message += f"• Минимальная: {min_dur}\n"
            message += f"• Максимальная: {max_dur}\n"
        
        # Последние отключения
        recent = db.get_recent_events(limit=5)
        if recent:
            message += f"\n📋 *Последние события:*\n"
            for event in recent[:5]:
                try:
                    event_time = datetime.fromisoformat(event['event_time'].replace('Z', '+00:00'))
                    time_str = event_time.strftime('%d.%m %H:%M')
                except (ValueError, AttributeError):
                    time_str = str(event['event_time'])
                
                if event['event_type'] == 'power_on':
                    dur = ""
                    if event['duration_seconds']:
                        dur = f" (длительность: {predictor.format_duration(event['duration_seconds'])})"
                    message += f"• ✅ {time_str}{dur}\n"
                else:
                    message += f"• ❌ {time_str}\n"
    
    await update.message.reply_text(message, parse_mode='Markdown')


async def forecast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /forecast"""
    # Парсим количество дней из аргументов
    days = 30
    if context.args and len(context.args) > 0:
        try:
            days = int(context.args[0])
            if days < 1 or days > 365:
                days = 30
        except:
            days = 30
    
    forecast_data = predictor.get_forecast(days=days)
    message = predictor.format_forecast_message(forecast_data)
    
    await update.message.reply_text(message, parse_mode='Markdown')


async def speedtest(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /speedtest"""
    await update.message.reply_text("🔄 Запускаю проверку скорости интернета...")
    
    result = system_utils.run_speedtest()
    
    if result['success']:
        message = "🌐 *Результаты Speedtest*\n\n"
        message += f"```\n{result['output']}\n```"
        await update.message.reply_text(message, parse_mode='Markdown')
    else:
        message = f"❌ Ошибка: {result.get('error', 'Неизвестная ошибка')}\n\n"
        if 'stderr' in result:
            message += f"Детали: {result['stderr']}"
        await update.message.reply_text(message)


async def system_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /system"""
    await update.message.reply_text("🔄 Получаю информацию о системе...")
    
    info = system_utils.get_system_info()
    message = system_utils.format_system_info(info)
    
    await update.message.reply_text(message, parse_mode='Markdown')


async def terminal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /terminal"""
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("❌ Доступ запрещен. Эта команда только для администраторов.")
        return
    
    message = """
🖥️ *Режим терминала*

Отправьте команду для выполнения. Доступные команды:
"""
    message += ", ".join([f"`{cmd}`" for cmd in ALLOWED_TERMINAL_COMMANDS])
    message += "\n\nИспользуйте /cancel для выхода из режима терминала."
    
    # Устанавливаем флаг режима терминала
    context.user_data['terminal_mode'] = True
    
    await update.message.reply_text(message, parse_mode='Markdown')


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /cancel"""
    context.user_data['terminal_mode'] = False
    await update.message.reply_text("✅ Режим терминала отключен.")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик обычных сообщений"""
    user_id = update.effective_user.id
    
    # Проверяем режим терминала
    if context.user_data.get('terminal_mode', False):
        if not is_admin(user_id):
            await update.message.reply_text("❌ Доступ запрещен.")
            context.user_data['terminal_mode'] = False
            return
        
        command = update.message.text
        result = system_utils.run_terminal_command(command)
        
        if result['success']:
            output = result['output']
            if not output:
                output = "Команда выполнена успешно (нет вывода)"
            
            # Разбиваем длинный вывод на части если нужно
            if len(output) > 4000:
                # Отправляем частями
                for i in range(0, len(output), 4000):
                    chunk = output[i:i+4000]
                    await update.message.reply_text(f"```\n{chunk}\n```", parse_mode='Markdown')
            else:
                await update.message.reply_text(f"```\n{output}\n```", parse_mode='Markdown')
        else:
            await update.message.reply_text(f"❌ Ошибка: {result.get('error', 'Неизвестная ошибка')}")
    else:
        await update.message.reply_text(
            "Используйте /help для списка доступных команд.\n"
            "Или используйте /terminal для входа в режим терминала."
        )


def main():
    """Главная функция запуска бота"""
    if not TELEGRAM_BOT_TOKEN or TELEGRAM_BOT_TOKEN == 'YOUR_BOT_TOKEN_HERE':
        print("ОШИБКА: Установите TELEGRAM_BOT_TOKEN в config.py или через переменную окружения!")
        return
    
    # Создаем приложение
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Регистрируем обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("status", status))
    application.add_handler(CommandHandler("stats", stats))
    application.add_handler(CommandHandler("forecast", forecast))
    application.add_handler(CommandHandler("speedtest", speedtest))
    application.add_handler(CommandHandler("system", system_info))
    application.add_handler(CommandHandler("terminal", terminal))
    application.add_handler(CommandHandler("cancel", cancel))
    
    # Обработчик обычных сообщений
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Запускаем бота
    logger.info("Бот запущен...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()

