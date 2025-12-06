# Raspberry Pi Power Monitor Bot

Telegram бот для мониторинга отключений электричества на Raspberry Pi Zero W2 с прогнозированием и системными утилитами.

## Возможности

- ⚡ Мониторинг включений/отключений электричества
- 📊 Сбор статистики отключений (длительность, частота, время)
- 🔮 Прогнозирование отключений на основе исторических данных
- 🌐 Проверка скорости интернета
- 💻 Информация о системе (CPU, память, диск, температура)
- 🖥️ Управление системой через терминал (для администраторов)
- 📱 Удобный интерфейс через Telegram

## Рекомендуемая ОС

**Raspberry Pi OS (32-bit) Lite** - оптимально для Raspberry Pi Zero W2
- Скачать: https://www.raspberrypi.com/software/
- Используйте Raspberry Pi Imager для записи на SD карту
- Минимальный размер SD карты: 8GB (рекомендуется 16GB+)

## Быстрая установка (автоматическая)

### 1. Клонирование репозитория

```bash
cd ~
git clone <URL_ВАШЕГО_РЕПОЗИТОРИЯ> rasp
cd rasp
```

### 2. Запуск автоустановщика

```bash
chmod +x install.sh
./install.sh
```

Автоустановщик автоматически:
- Установит все зависимости
- Настроит виртуальное окружение (опционально)
- Создаст systemd service для автозапуска (опционально)
- Настроит скрипт проверки обновлений

**📖 Подробная инструкция:** [INSTALL.md](INSTALL.md)  
**🚀 Быстрый старт с GitHub:** [QUICKSTART_GITHUB.md](QUICKSTART_GITHUB.md)

### 3. Настройка конфигурации

Откройте `config.py` и настройте:

- `TELEGRAM_BOT_TOKEN` - токен вашего Telegram бота (получить у [@BotFather](https://t.me/BotFather))
- `ADMIN_IDS` - список ID администраторов (можно узнать у [@userinfobot](https://t.me/userinfobot))

### 3. Создание Telegram бота

1. Откройте [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте `/newbot` и следуйте инструкциям
3. Скопируйте полученный токен в `config.py`

### 4. Проверка системы

Перед запуском проверьте систему:

```bash
python3 check_system.py
```

Скрипт проверит:
- Наличие всех файлов
- Синтаксис Python кода
- Установленные зависимости
- Настройку конфигурации

### 5. Запуск

```bash
python3 main.py
```

Для запуска в фоне (рекомендуется):

```bash
nohup python3 main.py > bot.log 2>&1 &
```

Или используйте systemd service (автоустановщик создаст его автоматически).

## Использование

### Команды бота

- `/start` - Начать работу
- `/status` - Текущий статус электричества
- `/stats [дни]` - Статистика отключений (по умолчанию 30 дней)
- `/forecast [дни]` - Прогноз отключений
- `/speedtest` - Проверить скорость интернета
- `/system` - Информация о системе
- `/terminal` - Режим терминала (только для администраторов)
- `/help` - Справка

### Примеры

```
/stats 7      # Статистика за последние 7 дней
/forecast 60  # Прогноз на основе данных за 60 дней
```

## Автозапуск через systemd

Создайте файл `/etc/systemd/system/power-monitor-bot.service`:

```ini
[Unit]
Description=Power Monitor Telegram Bot
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/rasp
ExecStart=/usr/bin/python3 /home/pi/rasp/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Затем:

```bash
sudo systemctl daemon-reload
sudo systemctl enable power-monitor-bot.service
sudo systemctl start power-monitor-bot.service
```

Проверка статуса:

```bash
sudo systemctl status power-monitor-bot.service
```

## Структура проекта

```
rasp/
├── main.py              # Главный файл запуска
├── telegram_bot.py      # Telegram бот
├── power_monitor.py     # Мониторинг электричества
├── database.py          # Работа с базой данных
├── predictor.py         # Прогнозирование
├── system_utils.py      # Системные утилиты
├── config.py            # Конфигурация
├── requirements.txt     # Зависимости
├── install.sh           # Автоустановщик
├── check_system.py     # Скрипт проверки системы
├── update_check.sh     # Скрипт проверки обновлений из GitHub
├── auto_push.sh        # Скрипт автоматической загрузки на GitHub
├── post_session_push.sh # Скрипт загрузки после сеанса работы
├── git_config.py       # Конфигурация Git репозитория
├── install.sh           # Автоустановщик
├── README.md            # Документация
├── INSTALL.md           # Подробная инструкция по установке
├── GITHUB_SETUP.md      # Настройка GitHub и автоматических обновлений
├── config.py.example    # Пример конфигурации
└── data/                # Данные (создается автоматически)
    ├── power_monitor.db # База данных
    └── last_boot_time.txt # Время последней загрузки
```

## Принцип работы

1. **Мониторинг включений**: Бот отслеживает загрузку системы Raspberry Pi. Когда Pi включается (загружается), это означает, что электричество включилось после отключения.

2. **Сбор статистики**: Все события включений записываются в базу данных SQLite с информацией о времени и длительности отключения.

3. **Прогнозирование**: На основе исторических данных вычисляется вероятность отключений в определенное время суток и день недели.

## Безопасность

- Команды терминала ограничены списком разрешенных команд
- Доступ к терминалу только для администраторов
- Ограничение длины вывода команд
- Таймауты на выполнение команд

## Обновление

### Автоматическая проверка обновлений

Скрипт `update_check.sh` автоматически проверяет и устанавливает обновления из GitHub:

```bash
# Ручная проверка
./update_check.sh

# Автоматический режим (без вопросов)
./update_check.sh --auto

# С автоматическим перезапуском service
./update_check.sh --auto --restart
```

### Настройка автоматической проверки через cron

Добавьте в crontab (проверка каждые 6 часов):

```bash
crontab -e
```

Добавьте строку:

```
0 */6 * * * /home/pi/rasp/update_check.sh --auto --restart >> /home/pi/rasp/update_check.log 2>&1
```

### Ручное обновление

```bash
cd ~/rasp
git pull
pip3 install -r requirements.txt --upgrade
sudo systemctl restart power-monitor-bot.service
```

**Репозиторий:** https://github.com/Man0175/rasp

Подробная инструкция по настройке GitHub: [GITHUB_SETUP.md](GITHUB_SETUP.md)

### Автоматическая загрузка изменений

После работы с проектом можно автоматически загрузить изменения:

```bash
# Автоматическая загрузка всех изменений
./auto_push.sh --auto

# Или с указанием сообщения
./auto_push.sh --message "Описание изменений"
```

Скрипт `post_session_push.sh` можно использовать для автоматической загрузки после сеанса работы.

**📖 Подробная инструкция:** [AUTO_PUSH.md](AUTO_PUSH.md)

## Требования

- Python 3.7+
- Raspberry Pi (протестировано на Zero W2)
- Интернет-соединение для работы Telegram бота
- Установленный `speedtest-cli` для проверки скорости (опционально)

## Лицензия

MIT

## Автор

Создано для мониторинга электричества на Raspberry Pi

