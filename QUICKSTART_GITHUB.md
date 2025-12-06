# Быстрый старт с GitHub

## 1. Создание репозитория на GitHub

1. Зайдите на https://github.com
2. Создайте новый репозиторий (New repository)
3. Название: `raspberry-pi-power-monitor` (или любое другое)
4. Выберите **Private** (рекомендуется)
5. **НЕ** создавайте README, .gitignore (они уже есть)
6. Нажмите "Create repository"

## 2. Первая загрузка на GitHub

На вашем компьютере (Windows):

```bash
cd C:\Users\Admin\Desktop\rasp

# Инициализация Git (если еще не сделано)
git init

# Добавление всех файлов
git add .

# Первый коммит
git commit -m "Initial commit: Raspberry Pi Power Monitor Bot"

# Подключение к GitHub (замените <USERNAME> и <REPO>)
git remote add origin https://github.com/<USERNAME>/<REPO>.git

# Переименование ветки в main
git branch -M main

# Загрузка на GitHub
git push -u origin main
```

## 3. Настройка на Raspberry Pi

```bash
# Клонирование репозитория
cd ~
git clone https://github.com/<USERNAME>/<REPO>.git rasp
cd rasp

# Запуск установщика
chmod +x install.sh
./install.sh

# Настройка config.py
nano config.py
# Установите TELEGRAM_BOT_TOKEN и ADMIN_IDS
```

## 4. Настройка автоматических обновлений

### Вариант 1: Автоматическая проверка через cron

```bash
crontab -e
```

Добавьте строку (проверка каждые 6 часов):

```
0 */6 * * * /home/pi/rasp/update_check.sh --auto --restart >> /home/pi/rasp/update_check.log 2>&1
```

### Вариант 2: Ручная проверка

```bash
cd ~/rasp
./update_check.sh
```

## 5. Работа с обновлениями

### На вашем компьютере (после изменений):

```bash
cd C:\Users\Admin\Desktop\rasp
git add .
git commit -m "Описание изменений"
git push
```

### На Raspberry Pi (автоматически):

Скрипт `update_check.sh` автоматически:
- Проверит наличие обновлений
- Сохранит локальные изменения (если есть)
- Установит обновления
- Обновит зависимости (если изменился requirements.txt)
- Перезапустит service (если указан флаг --restart)

## 6. Исключение config.py из репозитория

Важно! `config.py` с токенами не должен попадать в GitHub.

Убедитесь, что в `.gitignore` есть:
```
config.py
```

Если `config.py` уже в репозитории:

```bash
git rm --cached config.py
git commit -m "Remove config.py from repository"
git push
```

Используйте `config.py.example` как шаблон.

## Готово! 🎉

Теперь:
- Вы можете вносить изменения на компьютере
- Загружать их на GitHub через `git push`
- Raspberry Pi автоматически получит обновления через `update_check.sh`

