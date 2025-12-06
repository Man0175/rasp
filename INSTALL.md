# Инструкция по установке

## Рекомендуемая ОС для Raspberry Pi Zero W2

**Raspberry Pi OS (32-bit) Lite** - рекомендуется для Zero W2
- Минимальное использование ресурсов
- Быстрая загрузка
- Стабильная работа

**Альтернатива:** Raspberry Pi OS (32-bit) with desktop (если нужен графический интерфейс)

### Скачать ОС:
- Официальный сайт: https://www.raspberrypi.com/software/
- Используйте Raspberry Pi Imager для записи на SD карту
- Рекомендуемый размер SD карты: минимум 8GB (лучше 16GB+)

## Быстрая установка (автоматическая)

### 1. Подготовка Raspberry Pi

1. Установите Raspberry Pi OS на SD карту
2. Включите SSH (создайте файл `ssh` в корне boot раздела)
3. Подключите Pi к сети (WiFi или Ethernet)
4. Подключитесь по SSH: `ssh pi@raspberrypi.local` (или IP адрес)

### 2. Клонирование репозитория

```bash
cd ~
git clone <URL_ВАШЕГО_РЕПОЗИТОРИЯ> rasp
cd rasp
```

### 3. Запуск автоустановщика

```bash
chmod +x install.sh
./install.sh
```

Скрипт автоматически:
- Проверит и установит Python3
- Обновит систему
- Установит все зависимости
- Создаст виртуальное окружение (опционально)
- Настроит systemd service (опционально)

### 4. Настройка config.py

После установки отредактируйте `config.py`:

```bash
nano config.py
```

Установите:
- `TELEGRAM_BOT_TOKEN` - токен от @BotFather
- `ADMIN_IDS` - ваш Telegram ID (от @userinfobot)

### 5. Запуск

**Вариант 1: Ручной запуск**
```bash
# Если использовали venv
source venv/bin/activate

python3 main.py
```

**Вариант 2: Через systemd (автозапуск)**
```bash
sudo systemctl daemon-reload
sudo systemctl enable power-monitor-bot.service
sudo systemctl start power-monitor-bot.service

# Проверка статуса
sudo systemctl status power-monitor-bot.service
```

## Ручная установка (если автоустановщик не работает)

### 1. Установка зависимостей

```bash
sudo apt-get update
sudo apt-get install -y python3 python3-pip python3-venv git sqlite3
```

### 2. Установка Python пакетов

```bash
pip3 install -r requirements.txt
pip3 install speedtest-cli  # Опционально
```

### 3. Настройка и запуск

Следуйте инструкциям в `SETUP.md`

## Требования системы

- **ОС:** Raspberry Pi OS (32-bit) или совместимая
- **Python:** 3.7 или выше
- **Память:** минимум 512MB RAM (рекомендуется 1GB+)
- **Хранилище:** минимум 2GB свободного места
- **Интернет:** постоянное подключение для работы Telegram бота

## Устранение проблем

### Ошибка при установке зависимостей
```bash
sudo apt-get update
sudo apt-get install -y build-essential python3-dev
pip3 install --upgrade pip
```

### Проблемы с правами доступа
```bash
sudo chown -R $USER:$USER ~/rasp
chmod +x install.sh
```

### Бот не запускается
- Проверьте токен в `config.py`
- Убедитесь, что интернет работает: `ping 8.8.8.8`
- Проверьте логи: `journalctl -u power-monitor-bot.service -f`

### Низкая производительность на Zero W2
- Используйте Raspberry Pi OS Lite (без графики)
- Отключите ненужные сервисы
- Используйте виртуальное окружение для изоляции

## Проверка установки

После установки проверьте:

```bash
# Версия Python
python3 --version

# Установленные пакеты
pip3 list | grep -E "telegram|psutil|speedtest"

# Структура проекта
ls -la

# Проверка конфигурации
python3 -c "import config; print('Config OK')"
```

## Обновление

Для обновления проекта:

```bash
cd ~/rasp
git pull
pip3 install -r requirements.txt --upgrade
sudo systemctl restart power-monitor-bot.service  # Если используете service
```

