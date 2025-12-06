# Инструкция по установке и настройке

## Быстрый старт

### 1. Установка зависимостей

```bash
pip3 install -r requirements.txt
```

### 2. Создание Telegram бота

1. Откройте Telegram и найдите [@BotFather](https://t.me/BotFather)
2. Отправьте команду `/newbot`
3. Следуйте инструкциям и создайте бота
4. Скопируйте полученный токен (выглядит как `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 3. Получение вашего Telegram ID

1. Откройте [@userinfobot](https://t.me/userinfobot) в Telegram
2. Отправьте команду `/start`
3. Скопируйте ваш ID (число, например `123456789`)

### 4. Настройка config.py

Откройте файл `config.py` и измените:

```python
# Вставьте токен бота
TELEGRAM_BOT_TOKEN = 'ВАШ_ТОКЕН_БОТА'

# Добавьте ваш Telegram ID
ADMIN_IDS = [
    123456789,  # Замените на ваш ID
]
```

### 5. Запуск бота

```bash
python3 main.py
```

Бот должен запуститься и начать отвечать на команды в Telegram.

### 6. Автозапуск (опционально)

Для автоматического запуска при загрузке системы создайте systemd service:

```bash
sudo nano /etc/systemd/system/power-monitor-bot.service
```

Вставьте следующее содержимое (замените пути на ваши):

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

## Первое использование

1. Найдите вашего бота в Telegram
2. Отправьте `/start`
3. Попробуйте команды:
   - `/status` - проверить текущий статус
   - `/system` - информация о системе
   - `/speedtest` - проверить интернет

## Примечания

- Бот отслеживает включения электричества по загрузке системы
- При первом запуске статистики не будет - она начнет собираться после первого отключения
- Для работы speedtest нужно установить: `pip3 install speedtest-cli`
- Все данные хранятся в папке `data/`

## Устранение проблем

### Бот не отвечает
- Проверьте токен в `config.py`
- Убедитесь, что бот запущен: `ps aux | grep python3`
- Проверьте логи: `tail -f bot.log` (если запускали с логированием)

### Ошибка импорта модулей
- Убедитесь, что установлены все зависимости: `pip3 install -r requirements.txt`
- Проверьте версию Python: `python3 --version` (нужна 3.7+)

### Speedtest не работает
- Установите: `pip3 install speedtest-cli`
- Или используйте альтернативу: `pip3 install speedtest-cli2`

