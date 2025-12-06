"""
Конфигурация Git репозитория
"""
import os

# URL публичного репозитория GitHub
GITHUB_REPO_URL = os.getenv('GITHUB_REPO_URL', 'https://github.com/Man0175/rasp.git')

# Ветка для обновлений
GITHUB_BRANCH = os.getenv('GITHUB_BRANCH', 'main')

# Автоматическая загрузка изменений после работы
AUTO_PUSH_ENABLED = os.getenv('AUTO_PUSH_ENABLED', 'false').lower() == 'true'

