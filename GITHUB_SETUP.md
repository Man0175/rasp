# Настройка GitHub и автоматических обновлений

## 1. Создание репозитория на GitHub

1. Зайдите на https://github.com
2. Нажмите "New repository"
3. Название: `raspberry-pi-power-monitor` (или любое другое)
4. Выберите "Private" (рекомендуется, так как содержит конфигурацию)
5. НЕ создавайте README, .gitignore или лицензию (они уже есть)
6. Нажмите "Create repository"

## 2. Настройка Git на Raspberry Pi

### Первоначальная настройка (если еще не настроен Git)

```bash
git config --global user.name "Ваше Имя"
git config --global user.email "ваш@email.com"
```

### Инициализация репозитория

```bash
cd ~/rasp
git init
git add .
git commit -m "Initial commit: Raspberry Pi Power Monitor Bot"
```

### Подключение к GitHub

```bash
# Замените <USERNAME> и <REPO> на ваши данные
git remote add origin https://github.com/<USERNAME>/<REPO>.git
git branch -M main
git push -u origin main
```

## 3. Настройка автоматической загрузки изменений

### Вариант 1: Ручная загрузка (рекомендуется для начала)

```bash
# После внесения изменений
git add .
git commit -m "Описание изменений"
git push
```

### Вариант 2: Автоматическая загрузка через cron

Создайте скрипт для автоматического коммита и пуша:

```bash
nano ~/rasp/auto_push.sh
```

Вставьте:

```bash
#!/bin/bash
cd ~/rasp
git add .
git commit -m "Auto commit: $(date '+%Y-%m-%d %H:%M:%S')" || exit 0
git push || exit 0
```

Сделайте исполняемым:

```bash
chmod +x ~/rasp/auto_push.sh
```

Добавьте в crontab (загрузка каждый час):

```bash
crontab -e
```

Добавьте строку:

```
0 * * * * /home/pi/rasp/auto_push.sh >> /home/pi/rasp/auto_push.log 2>&1
```

## 4. Настройка автоматической проверки обновлений

Скрипт `update_check.sh` будет автоматически проверять обновления из GitHub.

### Ручной запуск проверки обновлений

```bash
./update_check.sh
```

### Автоматическая проверка через cron

Добавьте в crontab (проверка каждые 6 часов):

```bash
crontab -e
```

Добавьте:

```
0 */6 * * * /home/pi/rasp/update_check.sh >> /home/pi/rasp/update_check.log 2>&1
```

### Автоматическая проверка при запуске бота

Скрипт можно интегрировать в systemd service (см. `install.sh`)

## 5. Использование SSH ключей (рекомендуется)

Для удобства работы с GitHub без ввода пароля:

### Генерация SSH ключа

```bash
ssh-keygen -t ed25519 -C "ваш@email.com"
# Нажмите Enter для всех вопросов
```

### Добавление ключа в GitHub

```bash
cat ~/.ssh/id_ed25519.pub
```

Скопируйте вывод и:
1. Зайдите на GitHub → Settings → SSH and GPG keys
2. Нажмите "New SSH key"
3. Вставьте ключ и сохраните

### Изменение remote URL на SSH

```bash
git remote set-url origin git@github.com:<USERNAME>/<REPO>.git
```

## 6. Исключение конфиденциальных данных

Убедитесь, что `config.py` с токенами НЕ попадает в репозиторий:

```bash
# Проверьте .gitignore
cat .gitignore | grep config.py
```

Если `config.py` уже в репозитории:

```bash
git rm --cached config.py
git commit -m "Remove config.py from repository"
git push
```

Создайте шаблон конфигурации:

```bash
cp config.py config.py.example
# Отредактируйте config.py.example, заменив токены на YOUR_BOT_TOKEN_HERE
```

## 7. Работа с несколькими устройствами

Если у вас несколько Raspberry Pi:

1. Клонируйте репозиторий на каждое устройство
2. Настройте `config.py` на каждом устройстве отдельно
3. Используйте `update_check.sh` для синхронизации кода

## Полезные команды

```bash
# Проверить статус
git status

# Посмотреть историю
git log --oneline

# Отменить локальные изменения
git checkout -- .

# Получить последние изменения
git pull

# Посмотреть удаленные репозитории
git remote -v
```

