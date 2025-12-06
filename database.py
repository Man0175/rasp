"""
Модуль для работы с базой данных статистики отключений электричества
"""
import sqlite3
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from config import DATABASE_PATH


class PowerDatabase:
    """Класс для работы с базой данных отключений электричества"""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Инициализация базы данных и создание таблиц"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Таблица для записи включений (когда Pi загрузился = электричество включилось)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS power_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_time TIMESTAMP NOT NULL,
                event_type TEXT NOT NULL,  -- 'power_on' или 'power_off'
                duration_seconds INTEGER,  -- Длительность отключения (для power_on)
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица для статистики по часам
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS hourly_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hour INTEGER NOT NULL,  -- Час дня (0-23)
                day_of_week INTEGER NOT NULL,  -- День недели (0=понедельник, 6=воскресенье)
                event_count INTEGER DEFAULT 0,
                avg_duration REAL,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(hour, day_of_week)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def record_power_on(self, duration_seconds: Optional[int] = None):
        """Записать событие включения электричества"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO power_events (event_time, event_type, duration_seconds)
            VALUES (?, ?, ?)
        ''', (datetime.now().isoformat(), 'power_on', duration_seconds))
        
        conn.commit()
        conn.close()
    
    def record_power_off(self):
        """Записать событие отключения электричества"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO power_events (event_time, event_type, duration_seconds)
            VALUES (?, ?, ?)
        ''', (datetime.now().isoformat(), 'power_off', None))
        
        conn.commit()
        conn.close()
    
    def get_last_power_off(self) -> Optional[Dict]:
        """Получить последнее событие отключения"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM power_events 
            WHERE event_type = 'power_off' 
            ORDER BY event_time DESC 
            LIMIT 1
        ''')
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    def get_recent_events(self, limit: int = 10) -> List[Dict]:
        """Получить последние события"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM power_events 
            ORDER BY event_time DESC 
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_statistics(self, days: int = 30) -> Dict:
        """Получить статистику за последние N дней"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cutoff_date = datetime.now() - timedelta(days=days)
        cutoff_date_str = cutoff_date.isoformat()
        
        # Общее количество отключений
        cursor.execute('''
            SELECT COUNT(*) FROM power_events 
            WHERE event_type = 'power_on' 
            AND event_time >= ?
        ''', (cutoff_date_str,))
        total_outages = cursor.fetchone()[0]
        
        # Средняя длительность отключений
        cursor.execute('''
            SELECT AVG(duration_seconds) FROM power_events 
            WHERE event_type = 'power_on' 
            AND duration_seconds IS NOT NULL 
            AND event_time >= ?
        ''', (cutoff_date_str,))
        avg_duration = cursor.fetchone()[0] or 0
        
        # Минимальная и максимальная длительность
        cursor.execute('''
            SELECT MIN(duration_seconds), MAX(duration_seconds) 
            FROM power_events 
            WHERE event_type = 'power_on' 
            AND duration_seconds IS NOT NULL 
            AND event_time >= ?
        ''', (cutoff_date_str,))
        min_max = cursor.fetchone()
        min_duration = min_max[0] or 0
        max_duration = min_max[1] or 0
        
        # Статистика по дням недели
        cursor.execute('''
            SELECT 
                strftime('%w', event_time) as day_of_week,
                COUNT(*) as count
            FROM power_events 
            WHERE event_type = 'power_on' 
            AND event_time >= ?
            GROUP BY day_of_week
            ORDER BY count DESC
        ''', (cutoff_date_str,))
        day_stats = {row[0]: row[1] for row in cursor.fetchall()}
        
        # Статистика по часам
        cursor.execute('''
            SELECT 
                strftime('%H', event_time) as hour,
                COUNT(*) as count
            FROM power_events 
            WHERE event_type = 'power_on' 
            AND event_time >= ?
            GROUP BY hour
            ORDER BY count DESC
        ''', (cutoff_date_str,))
        hour_stats = {row[0]: row[1] for row in cursor.fetchall()}
        
        conn.close()
        
        return {
            'total_outages': total_outages,
            'avg_duration_seconds': avg_duration,
            'min_duration_seconds': min_duration,
            'max_duration_seconds': max_duration,
            'day_of_week_stats': day_stats,
            'hour_stats': hour_stats,
            'period_days': days
        }
    
    def get_all_outages(self) -> List[Dict]:
        """Получить все отключения с длительностью"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM power_events 
            WHERE event_type = 'power_on' 
            ORDER BY event_time DESC
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]

