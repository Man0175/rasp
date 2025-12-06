"""
Модуль для мониторинга включений электричества
Отслеживает загрузку системы (когда Pi включается = электричество включилось)
"""
import os
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
from config import BOOT_TIME_FILE
from database import PowerDatabase


class PowerMonitor:
    """Класс для мониторинга включений электричества"""
    
    def __init__(self):
        self.db = PowerDatabase()
        self.boot_time_file = Path(BOOT_TIME_FILE)
        self.boot_time_file.parent.mkdir(parents=True, exist_ok=True)
        self.check_boot()
    
    def get_system_uptime(self) -> float:
        """Получить время работы системы в секундах"""
        try:
            with open('/proc/uptime', 'r') as f:
                uptime_seconds = float(f.read().split()[0])
            return uptime_seconds
        except:
            return 0.0
    
    def get_last_boot_time(self) -> Optional[datetime]:
        """Получить время последней загрузки из файла"""
        if not self.boot_time_file.exists():
            return None
        
        try:
            with open(self.boot_time_file, 'r') as f:
                timestamp = float(f.read().strip())
            return datetime.fromtimestamp(timestamp)
        except:
            return None
    
    def save_boot_time(self, boot_time: datetime):
        """Сохранить время загрузки в файл"""
        with open(self.boot_time_file, 'w') as f:
            f.write(str(boot_time.timestamp()))
    
    def check_boot(self):
        """Проверить, была ли новая загрузка системы"""
        uptime = self.get_system_uptime()
        current_time = datetime.now()
        
        # Если система работает меньше 5 минут, считаем что это новая загрузка
        if uptime < 300:  # 5 минут
            last_boot_time = self.get_last_boot_time()
            
            # Если есть запись о предыдущей загрузке, значит было отключение
            if last_boot_time:
                # Вычисляем длительность отключения
                time_diff = current_time - last_boot_time
                duration_seconds = int(time_diff.total_seconds())
                
                # Записываем событие включения (электричество включилось)
                self.db.record_power_on(duration_seconds=duration_seconds)
                
                print(f"Обнаружено включение электричества после отключения длительностью {duration_seconds} секунд")
            else:
                # Первый запуск или нет данных
                self.db.record_power_on(duration_seconds=None)
                print("Первая запись включения электричества")
            
            # Сохраняем текущее время загрузки
            boot_time = current_time - timedelta(seconds=uptime)
            self.save_boot_time(boot_time)
        else:
            # Система работает давно, просто обновляем время загрузки если нужно
            last_boot_time = self.get_last_boot_time()
            if not last_boot_time:
                boot_time = current_time - timedelta(seconds=uptime)
                self.save_boot_time(boot_time)
    
    def get_current_status(self) -> dict:
        """Получить текущий статус системы"""
        uptime = self.get_system_uptime()
        boot_time = datetime.now() - timedelta(seconds=uptime)
        last_boot_time = self.get_last_boot_time()
        
        return {
            'uptime_seconds': uptime,
            'boot_time': boot_time,
            'last_recorded_boot': last_boot_time,
            'is_power_on': True  # Если система работает, значит электричество есть
        }

