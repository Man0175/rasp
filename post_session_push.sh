#!/bin/bash

# Скрипт для автоматической загрузки изменений на GitHub после сеанса работы
# Этот скрипт вызывается автоматически после завершения работы с проектом

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Проверяем, есть ли изменения
if [ ! -d .git ]; then
    # Инициализируем git если еще не инициализирован
    git init
    git branch -M main
    
    # Настраиваем remote из git_config.py
    if [ -f "git_config.py" ]; then
        GITHUB_REPO_URL=$(python3 -c "import git_config; print(git_config.GITHUB_REPO_URL)" 2>/dev/null || echo "")
        if [ -n "$GITHUB_REPO_URL" ] && [ "$GITHUB_REPO_URL" != "https://github.com/YOUR_USERNAME/YOUR_REPO.git" ]; then
            git remote add origin "$GITHUB_REPO_URL" 2>/dev/null || true
        fi
    fi
fi

# Проверяем наличие изменений
if git diff --quiet && git diff --cached --quiet 2>/dev/null; then
    echo "Нет изменений для загрузки"
    exit 0
fi

# Загружаем изменения
echo "Загрузка изменений на GitHub..."
./auto_push.sh --auto 2>&1 | tee -a post_session_push.log

