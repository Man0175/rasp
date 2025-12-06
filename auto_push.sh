#!/bin/bash

# Скрипт для автоматической загрузки изменений на GitHub
# Использование: ./auto_push.sh [--message "Commit message"]

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Цвета для вывода
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Загрузка конфигурации
if [ -f "git_config.py" ]; then
    GITHUB_REPO_URL=$(python3 -c "import git_config; print(git_config.GITHUB_REPO_URL)" 2>/dev/null || echo "")
    GITHUB_BRANCH=$(python3 -c "import git_config; print(git_config.GITHUB_BRANCH)" 2>/dev/null || echo "main")
    AUTO_PUSH_ENABLED=$(python3 -c "import git_config; print(git_config.AUTO_PUSH_ENABLED)" 2>/dev/null || echo "False")
fi

GITHUB_BRANCH=${GITHUB_BRANCH:-main}

# Парсинг аргументов
COMMIT_MESSAGE=""
if [ "$1" = "--message" ] && [ -n "$2" ]; then
    COMMIT_MESSAGE="$2"
elif [ "$1" = "--auto" ]; then
    COMMIT_MESSAGE="Auto commit: $(date '+%Y-%m-%d %H:%M:%S')"
fi

# Проверка, что мы в git репозитории
if [ ! -d .git ]; then
    log_info "Инициализация git репозитория..."
    git init
    git branch -M "$GITHUB_BRANCH"
fi

# Настройка remote
if [ -n "$GITHUB_REPO_URL" ] && [ "$GITHUB_REPO_URL" != "https://github.com/YOUR_USERNAME/YOUR_REPO.git" ]; then
    if ! git remote | grep -q origin; then
        log_info "Настройка remote..."
        git remote add origin "$GITHUB_REPO_URL"
    elif [ "$(git remote get-url origin 2>/dev/null)" != "$GITHUB_REPO_URL" ]; then
        log_info "Обновление remote URL..."
        git remote set-url origin "$GITHUB_REPO_URL"
    fi
else
    # Если не задан в конфиге, используем дефолтный
    if ! git remote | grep -q origin; then
        GITHUB_REPO_URL="https://github.com/Man0175/rasp.git"
        log_info "Использование дефолтного репозитория: $GITHUB_REPO_URL"
        git remote add origin "$GITHUB_REPO_URL"
    else
        GITHUB_REPO_URL=$(git remote get-url origin)
    fi
fi

# Проверка наличия изменений
if git diff --quiet && git diff --cached --quiet; then
    log_info "Нет изменений для коммита"
    exit 0
fi

# Показываем статус
log_info "Изменения для коммита:"
git status --short

# Если сообщение не задано, запрашиваем
if [ -z "$COMMIT_MESSAGE" ]; then
    echo ""
    read -p "Введите сообщение коммита (или Enter для автоматического): " user_message
    COMMIT_MESSAGE=${user_message:-"Auto commit: $(date '+%Y-%m-%d %H:%M:%S')"}
fi

# Добавляем все изменения (кроме исключенных в .gitignore)
log_info "Добавление изменений..."
git add .

# Проверяем, что есть что коммитить
if git diff --cached --quiet; then
    log_warn "Нет изменений для коммита (возможно, все исключено в .gitignore)"
    exit 0
fi

# Коммит
log_info "Создание коммита..."
git commit -m "$COMMIT_MESSAGE" || {
    log_error "Ошибка при создании коммита"
    exit 1
}

# Получаем текущую ветку
CURRENT_BRANCH=$(git branch --show-current 2>/dev/null || echo "$GITHUB_BRANCH")

# Push
log_info "Загрузка на GitHub..."
if git push -u origin "$CURRENT_BRANCH" 2>&1; then
    log_info "✅ Изменения успешно загружены на GitHub!"
    log_info "Репозиторий: $GITHUB_REPO_URL"
    log_info "Ветка: $CURRENT_BRANCH"
else
    log_error "Ошибка при загрузке на GitHub"
    log_warn "Возможные причины:"
    log_warn "1. Нет доступа к репозиторию"
    log_warn "2. Репозиторий не существует"
    log_warn "3. Нет интернет-соединения"
    log_info "Попробуйте выполнить вручную: git push -u origin $CURRENT_BRANCH"
    exit 1
fi

