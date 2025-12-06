# Инструкция по загрузке на GitHub

## Вариант 1: Установка Git и загрузка через командную строку

### Шаг 1: Установите Git for Windows

1. Скачайте Git: https://git-scm.com/download/win
2. Установите с настройками по умолчанию
3. Перезапустите терминал

### Шаг 2: Настройте Git (первый раз)

```bash
git config --global user.name "Ваше Имя"
git config --global user.email "ваш@email.com"
```

### Шаг 3: Инициализация и загрузка

```bash
cd C:\Users\Admin\Desktop\rasp

# Инициализация репозитория
git init
git branch -M main

# Добавление всех файлов
git add .

# Создание первого коммита
git commit -m "Initial commit: Raspberry Pi Power Monitor Bot"

# Подключение к GitHub
git remote add origin https://github.com/Man0175/rasp.git

# Загрузка на GitHub
git push -u origin main
```

## Вариант 2: Использование GitHub Desktop

1. Скачайте GitHub Desktop: https://desktop.github.com/
2. Войдите в свой аккаунт GitHub
3. File → Add Local Repository
4. Выберите папку `C:\Users\Admin\Desktop\rasp`
5. Нажмите "Publish repository"
6. Выберите репозиторий `Man0175/rasp`

## Вариант 3: Использование веб-интерфейса GitHub

1. Зайдите на https://github.com/Man0175/rasp
2. Нажмите "uploading an existing file"
3. Перетащите все файлы из папки `rasp` (кроме `config.py` и папки `data`)
4. Введите сообщение коммита: "Initial commit"
5. Нажмите "Commit changes"

## Важно!

**НЕ загружайте на GitHub:**
- `config.py` - содержит токены (уже в .gitignore)
- `data/` - база данных (уже в .gitignore)
- `__pycache__/` - кэш Python (уже в .gitignore)

Эти файлы автоматически исключены благодаря `.gitignore`.

## После загрузки

На Raspberry Pi выполните:

```bash
cd ~/rasp
git pull
```

Или используйте скрипт обновления:

```bash
./update_check.sh --auto
```

