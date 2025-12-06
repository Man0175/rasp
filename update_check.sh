#!/bin/bash

# Скрипт для автоматической проверки и установки обновлений из GitHub
# Использование: ./update_check.sh [--auto] [--restart]

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Загрузка конфигурации из git_config.py
if [ -f "git_config.py" ]; then
    GITHUB_REPO_URL=$(python3 -c "import git_config; print(git_config.GITHUB_REPO_URL)" 2>/dev/null || echo "")
    GITHUB_BRANCH=$(python3 -c "import git_config; print(git_config.GITHUB_BRANCH)" 2>/dev/null || echo "main")
fi

# Если не задан в конфиге, используем дефолтный репозиторий
if [ -z "$GITHUB_REPO_URL" ] || [ "$GITHUB_REPO_URL" = "https://github.com/YOUR_USERNAME/YOUR_REPO.git" ]; then
    # Дефолтный репозиторий
    GITHUB_REPO_URL="https://github.com/Man0175/rasp.git"
fi

GITHUB_BRANCH=${GITHUB_BRANCH:-main}

AUTO_MODE=false
RESTART_SERVICE=false

# Парсинг аргументов
while [[ $# -gt 0 ]]; do
    case $1 in
        --auto)
            AUTO_MODE=true
            shift
            ;;
        --restart)
            RESTART_SERVICE=true
            shift
            ;;
        *)
            echo "Неизвестный аргумент: $1"
            echo "Использование: $0 [--auto] [--restart]"
            exit 1
            ;;
    esac
done

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Проверка, что мы в git репозитории
if [ ! -d .git ]; then
    log_error "Это не git репозиторий!"
    log_info "Инициализируйте репозиторий: git init"
    exit 1
fi

# Проверка наличия remote
if ! git remote | grep -q origin; then
    log_error "Remote 'origin' не настроен!"
    log_info "Настройте remote: git remote add origin <URL>"
    exit 1
fi

# Получаем текущую ветку
CURRENT_BRANCH=$(git branch --show-current)
log_info "Текущая ветка: $CURRENT_BRANCH"

# Сохраняем текущее состояние
CURRENT_COMMIT=$(git rev-parse HEAD)
log_info "Текущий коммит: ${CURRENT_COMMIT:0:7}"

# Проверяем наличие незакоммиченных изменений
if ! git diff-index --quiet HEAD --; then
    log_warn "Обнаружены незакоммиченные изменения!"
    
    if [ "$AUTO_MODE" = false ]; then
        echo ""
        echo "Что делать с незакоммиченными изменениями?"
        echo "1) Сохранить и закоммитить (stash)"
        echo "2) Отменить изменения (reset --hard)"
        echo "3) Пропустить обновление"
        read -p "Выберите вариант [1-3]: " choice
        
        case $choice in
            1)
                log_info "Сохраняю изменения в stash..."
                git stash push -m "Auto stash before update $(date '+%Y-%m-%d %H:%M:%S')"
                STASHED=true
                ;;
            2)
                log_warn "Отменяю все локальные изменения..."
                git reset --hard HEAD
                STASHED=false
                ;;
            3)
                log_info "Пропускаю обновление"
                exit 0
                ;;
            *)
                log_error "Неверный выбор"
                exit 1
                ;;
        esac
    else
        # В автоматическом режиме сохраняем в stash
        log_info "Автоматически сохраняю изменения в stash..."
        git stash push -m "Auto stash before update $(date '+%Y-%m-%d %H:%M:%S')"
        STASHED=true
    fi
else
    STASHED=false
fi

# Получаем обновления из GitHub
log_info "Получаю обновления из GitHub..."
if ! git fetch origin "$CURRENT_BRANCH"; then
    log_error "Не удалось получить обновления из GitHub"
    exit 1
fi

# Проверяем, есть ли новые коммиты
REMOTE_COMMIT=$(git rev-parse "origin/$CURRENT_BRANCH")

if [ "$CURRENT_COMMIT" = "$REMOTE_COMMIT" ]; then
    log_info "Обновлений нет. Система актуальна."
    
    # Восстанавливаем stash если был
    if [ "$STASHED" = true ]; then
        log_info "Восстанавливаю сохраненные изменения..."
        git stash pop || true
    fi
    
    exit 0
fi

log_info "Обнаружены обновления!"
log_info "Новый коммит: ${REMOTE_COMMIT:0:7}"

# Показываем что изменилось
echo ""
log_info "Изменения:"
git log --oneline "$CURRENT_COMMIT..$REMOTE_COMMIT" | head -10
echo ""

if [ "$AUTO_MODE" = false ]; then
    read -p "Установить обновления? (y/n) [y]: " confirm
    confirm=${confirm:-y}
    
    if [ "$confirm" != "y" ]; then
        log_info "Обновление отменено"
        
        # Восстанавливаем stash если был
        if [ "$STASHED" = true ]; then
            log_info "Восстанавливаю сохраненные изменения..."
            git stash pop || true
        fi
        
        exit 0
    fi
fi

# Устанавливаем обновления
log_info "Устанавливаю обновления..."
if ! git merge "origin/$CURRENT_BRANCH"; then
    log_error "Конфликт при слиянии!"
    log_warn "Разрешите конфликты вручную и выполните: git merge --continue"
    
    # Восстанавливаем stash если был
    if [ "$STASHED" = true ]; then
        log_info "Восстанавливаю сохраненные изменения..."
        git stash pop || true
    fi
    
    exit 1
fi

# Обновляем зависимости если изменился requirements.txt
if git diff --name-only "$CURRENT_COMMIT" "$REMOTE_COMMIT" | grep -q "requirements.txt"; then
    log_info "Обнаружены изменения в requirements.txt"
    log_info "Обновляю зависимости..."
    
    if [ -d "venv" ]; then
        source venv/bin/activate
    fi
    
    pip3 install -r requirements.txt --upgrade
    log_info "Зависимости обновлены"
fi

# Восстанавливаем stash если был
if [ "$STASHED" = true ]; then
    log_info "Восстанавливаю сохраненные изменения..."
    if ! git stash pop; then
        log_warn "Не удалось автоматически восстановить изменения. Проверьте: git stash list"
    fi
fi

log_info "✅ Обновление завершено успешно!"

# Перезапуск service если нужно
if [ "$RESTART_SERVICE" = true ]; then
    if systemctl is-active --quiet power-monitor-bot.service; then
        log_info "Перезапускаю service..."
        sudo systemctl restart power-monitor-bot.service
        log_info "Service перезапущен"
    else
        log_warn "Service не запущен, пропускаю перезапуск"
    fi
elif [ "$AUTO_MODE" = false ]; then
    if systemctl is-active --quiet power-monitor-bot.service; then
        read -p "Перезапустить service? (y/n) [y]: " restart
        restart=${restart:-y}
        
        if [ "$restart" = "y" ]; then
            log_info "Перезапускаю service..."
            sudo systemctl restart power-monitor-bot.service
            log_info "Service перезапущен"
        fi
    fi
fi

echo ""
log_info "🎉 Все готово! Система обновлена."

