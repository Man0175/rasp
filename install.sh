#!/bin/bash

# Автоматический установщик для Raspberry Pi Power Monitor Bot
# Для Raspberry Pi Zero W2

set -e  # Остановка при ошибке

echo "=========================================="
echo "  Raspberry Pi Power Monitor Bot"
echo "  Автоматическая установка"
echo "=========================================="
echo ""

# Проверка, что скрипт запущен на Raspberry Pi
if [ ! -f /proc/device-tree/model ]; then
    echo "⚠️  Внимание: Не похоже на Raspberry Pi. Продолжаем установку..."
else
    MODEL=$(cat /proc/device-tree/model)
    echo "✅ Обнаружено устройство: $MODEL"
fi

# Проверка Python
echo ""
echo "📦 Проверка Python..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 не установлен. Установка Python3..."
    sudo apt-get update
    sudo apt-get install -y python3 python3-pip
else
    PYTHON_VERSION=$(python3 --version)
    echo "✅ $PYTHON_VERSION"
fi

# Обновление системы
echo ""
echo "🔄 Обновление системы..."
sudo apt-get update
sudo apt-get upgrade -y

# Установка зависимостей системы
echo ""
echo "📦 Установка системных зависимостей..."
sudo apt-get install -y \
    python3-pip \
    python3-venv \
    git \
    sqlite3

# Создание виртуального окружения (опционально, но рекомендуется)
echo ""
read -p "Создать виртуальное окружение? (y/n) [y]: " CREATE_VENV
CREATE_VENV=${CREATE_VENV:-y}

if [ "$CREATE_VENV" = "y" ]; then
    echo "🔧 Создание виртуального окружения..."
    python3 -m venv venv
    source venv/bin/activate
    echo "✅ Виртуальное окружение создано и активировано"
    echo "💡 Для активации в будущем используйте: source venv/bin/activate"
else
    echo "⏭️  Пропуск создания виртуального окружения"
fi

# Установка Python зависимостей
echo ""
echo "📦 Установка Python зависимостей..."
pip3 install --upgrade pip
pip3 install -r requirements.txt

# Установка speedtest-cli (опционально)
echo ""
read -p "Установить speedtest-cli для проверки скорости интернета? (y/n) [y]: " INSTALL_SPEEDTEST
INSTALL_SPEEDTEST=${INSTALL_SPEEDTEST:-y}

if [ "$INSTALL_SPEEDTEST" = "y" ]; then
    echo "📦 Установка speedtest-cli..."
    pip3 install speedtest-cli
    echo "✅ speedtest-cli установлен"
else
    echo "⏭️  Пропуск установки speedtest-cli"
fi

# Создание директории для данных
echo ""
echo "📁 Создание директорий..."
mkdir -p data
chmod 755 data
echo "✅ Директории созданы"

# Настройка конфигурации
echo ""
echo "⚙️  Настройка конфигурации..."
if [ ! -f config.py ]; then
    echo "❌ Файл config.py не найден!"
    exit 1
fi

# Проверка токена бота
if grep -q "YOUR_BOT_TOKEN_HERE" config.py; then
    echo ""
    echo "⚠️  ВНИМАНИЕ: Необходимо настроить config.py!"
    echo ""
    echo "1. Создайте бота через @BotFather в Telegram"
    echo "2. Получите ваш Telegram ID через @userinfobot"
    echo "3. Отредактируйте config.py:"
    echo "   - Установите TELEGRAM_BOT_TOKEN"
    echo "   - Добавьте ваш ID в ADMIN_IDS"
    echo ""
    read -p "Нажмите Enter после настройки config.py..."
fi

# Создание systemd service (опционально)
echo ""
read -p "Создать systemd service для автозапуска? (y/n) [y]: " CREATE_SERVICE
CREATE_SERVICE=${CREATE_SERVICE:-y}

if [ "$CREATE_SERVICE" = "y" ]; then
    echo "🔧 Создание systemd service..."
    
    # Получаем текущую директорию
    CURRENT_DIR=$(pwd)
    USER=$(whoami)
    
    # Определяем путь к Python
    if [ -d "venv" ]; then
        PYTHON_PATH="$CURRENT_DIR/venv/bin/python3"
    else
        PYTHON_PATH=$(which python3)
    fi
    
    # Создаем service файл
    SERVICE_FILE="/etc/systemd/system/power-monitor-bot.service"
    
    sudo tee $SERVICE_FILE > /dev/null <<EOF
[Unit]
Description=Power Monitor Telegram Bot
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$CURRENT_DIR
ExecStart=$PYTHON_PATH $CURRENT_DIR/main.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF
    
    echo "✅ Service файл создан: $SERVICE_FILE"
    echo ""
    echo "Для управления service используйте:"
    echo "  sudo systemctl daemon-reload"
    echo "  sudo systemctl enable power-monitor-bot.service"
    echo "  sudo systemctl start power-monitor-bot.service"
    echo "  sudo systemctl status power-monitor-bot.service"
fi

# Настройка скриптов Git
echo ""
echo "🔧 Настройка скриптов Git..."
chmod +x update_check.sh
chmod +x auto_push.sh
chmod +x post_session_push.sh
echo "✅ Скрипты Git готовы к использованию"

# Финальная проверка
echo ""
echo "=========================================="
echo "✅ Установка завершена!"
echo "=========================================="
echo ""
echo "📋 Следующие шаги:"
echo ""
echo "1. Настройте config.py:"
echo "   - Установите TELEGRAM_BOT_TOKEN"
echo "   - Добавьте ваш Telegram ID в ADMIN_IDS"
echo ""
echo "2. Запустите бота:"
if [ -d "venv" ]; then
    echo "   source venv/bin/activate"
fi
echo "   python3 main.py"
echo ""
if [ "$CREATE_SERVICE" = "y" ]; then
    echo "3. Или используйте systemd service:"
    echo "   sudo systemctl start power-monitor-bot.service"
    echo ""
fi
echo "📖 Документация: README.md и SETUP.md"
echo ""
echo "Удачи! 🚀"

