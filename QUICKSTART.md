# Быстрый старт

## 1. Установка ОС на Raspberry Pi Zero W2

**Рекомендуемая ОС:** Raspberry Pi OS (32-bit) Lite
- Скачать: https://www.raspberrypi.com/software/
- Записать на SD карту через Raspberry Pi Imager
- Минимальный размер SD: 8GB (лучше 16GB+)

## 2. Подключение к Raspberry Pi

```bash
ssh pi@raspberrypi.local
# или
ssh pi@<IP_АДРЕС>
```

## 3. Клонирование и установка

```bash
cd ~
git clone <URL_ВАШЕГО_РЕПОЗИТОРИЯ> rasp
cd rasp
chmod +x install.sh
./install.sh
```

## 4. Настройка

Отредактируйте `config.py`:

```bash
nano config.py
```

Установите:
- `TELEGRAM_BOT_TOKEN` - от @BotFather
- `ADMIN_IDS` - ваш Telegram ID от @userinfobot

## 5. Проверка

```bash
python3 check_system.py
```

## 6. Запуск

**Вариант 1: Ручной запуск**
```bash
python3 main.py
```

**Вариант 2: Автозапуск (через systemd)**
```bash
sudo systemctl start power-monitor-bot.service
sudo systemctl enable power-monitor-bot.service
```

## Готово! 🎉

Найдите вашего бота в Telegram и отправьте `/start`

