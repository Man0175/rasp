#!/usr/bin/env python3
"""
Скрипт для проверки системы на ошибки перед запуском
"""
import sys
import importlib.util

def check_imports():
    """Проверка всех импортов"""
    modules = [
        'telegram',
        'psutil',
        'sqlite3',
        'datetime',
        'pathlib',
        'subprocess',
        'platform',
        'os',
        'logging'
    ]
    
    failed = []
    for module in modules:
        try:
            if module == 'telegram':
                import telegram
                print(f"✅ telegram (версия: {telegram.__version__})")
            elif module == 'psutil':
                import psutil
                print(f"✅ psutil (версия: {psutil.__version__})")
            else:
                __import__(module)
                print(f"✅ {module}")
        except ImportError as e:
            print(f"❌ {module}: {e}")
            failed.append(module)
    
    return len(failed) == 0

def check_files():
    """Проверка наличия всех файлов"""
    required_files = [
        'config.py',
        'database.py',
        'power_monitor.py',
        'predictor.py',
        'system_utils.py',
        'telegram_bot.py',
        'main.py',
        'requirements.txt'
    ]
    
    missing = []
    for file in required_files:
        try:
            with open(file, 'r'):
                print(f"✅ {file}")
        except FileNotFoundError:
            print(f"❌ {file} - не найден")
            missing.append(file)
    
    return len(missing) == 0

def check_config():
    """Проверка конфигурации"""
    try:
        import config
        
        errors = []
        
        if config.TELEGRAM_BOT_TOKEN == 'YOUR_BOT_TOKEN_HERE':
            print("⚠️  TELEGRAM_BOT_TOKEN не настроен")
            errors.append('token')
        else:
            print("✅ TELEGRAM_BOT_TOKEN настроен")
        
        if not config.ADMIN_IDS:
            print("⚠️  ADMIN_IDS пуст (все пользователи будут иметь доступ)")
        else:
            print(f"✅ ADMIN_IDS настроен ({len(config.ADMIN_IDS)} администраторов)")
        
        return len(errors) == 0
    except Exception as e:
        print(f"❌ Ошибка при проверке config.py: {e}")
        return False

def check_syntax():
    """Проверка синтаксиса Python файлов"""
    python_files = [
        'config.py',
        'database.py',
        'power_monitor.py',
        'predictor.py',
        'system_utils.py',
        'telegram_bot.py',
        'main.py'
    ]
    
    errors = []
    for file in python_files:
        try:
            with open(file, 'r') as f:
                code = f.read()
            compile(code, file, 'exec')
            print(f"✅ {file} - синтаксис корректен")
        except SyntaxError as e:
            print(f"❌ {file} - синтаксическая ошибка: {e}")
            errors.append(file)
        except Exception as e:
            print(f"⚠️  {file} - ошибка проверки: {e}")
    
    return len(errors) == 0

def main():
    """Главная функция проверки"""
    print("=" * 50)
    print("Проверка системы Raspberry Pi Power Monitor Bot")
    print("=" * 50)
    print()
    
    all_ok = True
    
    print("📦 Проверка файлов...")
    if not check_files():
        all_ok = False
    print()
    
    print("🐍 Проверка синтаксиса...")
    if not check_syntax():
        all_ok = False
    print()
    
    print("📚 Проверка импортов...")
    if not check_imports():
        all_ok = False
        print("\n💡 Установите недостающие модули: pip3 install -r requirements.txt")
    print()
    
    print("⚙️  Проверка конфигурации...")
    check_config()
    print()
    
    print("=" * 50)
    if all_ok:
        print("✅ Все проверки пройдены! Система готова к запуску.")
        print("\n💡 Не забудьте настроить config.py перед запуском!")
        return 0
    else:
        print("❌ Обнаружены ошибки. Исправьте их перед запуском.")
        return 1

if __name__ == '__main__':
    sys.exit(main())

