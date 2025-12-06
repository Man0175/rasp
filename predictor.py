"""
Модуль для прогнозирования отключений электричества
"""
from datetime import datetime, timedelta
from typing import Dict, List
from database import PowerDatabase
from config import FORECAST_HOURS, MIN_DATA_POINTS


class PowerPredictor:
    """Класс для прогнозирования отключений электричества"""
    
    def __init__(self):
        self.db = PowerDatabase()
    
    def calculate_probability(self, hour: int, day_of_week: int, stats: Dict) -> float:
        """Вычислить вероятность отключения для конкретного часа и дня недели"""
        # Получаем статистику по часам и дням недели
        hour_stats = stats.get('hour_stats', {})
        day_stats = stats.get('day_of_week_stats', {})
        
        # Количество отключений в этот час
        hour_count = hour_stats.get(str(hour).zfill(2), 0)
        
        # Количество отключений в этот день недели
        day_count = day_stats.get(str(day_of_week), 0)
        
        total_outages = stats.get('total_outages', 0)
        
        if total_outages == 0:
            return 0.0
        
        # Простая модель: вероятность = (частота в этот час + частота в этот день) / (2 * общее количество)
        hour_prob = hour_count / total_outages if total_outages > 0 else 0
        day_prob = day_count / total_outages if total_outages > 0 else 0
        
        # Средняя вероятность
        probability = (hour_prob + day_prob) / 2
        
        # Нормализуем до 0-100%
        return min(probability * 100, 100.0)
    
    def predict_next_outage(self, stats: Dict) -> Dict:
        """Спрогнозировать следующее отключение"""
        if stats['total_outages'] < MIN_DATA_POINTS:
            return {
                'can_predict': False,
                'reason': f'Недостаточно данных для прогноза (нужно минимум {MIN_DATA_POINTS} отключений)'
            }
        
        current_time = datetime.now()
        predictions = []
        
        # Прогнозируем на следующие N часов
        for i in range(FORECAST_HOURS):
            future_time = current_time + timedelta(hours=i)
            hour = future_time.hour
            day_of_week = future_time.weekday()
            
            probability = self.calculate_probability(hour, day_of_week, stats)
            
            predictions.append({
                'time': future_time,
                'hour': hour,
                'day_of_week': day_of_week,
                'probability': probability
            })
        
        # Находим время с максимальной вероятностью
        max_prob = max(predictions, key=lambda x: x['probability'])
        
        # Средняя длительность отключения
        avg_duration = stats.get('avg_duration_seconds', 0)
        
        return {
            'can_predict': True,
            'next_likely_outage': {
                'time': max_prob['time'],
                'probability': max_prob['probability']
            },
            'avg_duration_seconds': avg_duration,
            'forecast_hours': FORECAST_HOURS,
            'all_predictions': predictions[:24]  # Первые 24 часа
        }
    
    def get_forecast(self, days: int = 30) -> Dict:
        """Получить прогноз на основе статистики"""
        stats = self.db.get_statistics(days=days)
        prediction = self.predict_next_outage(stats)
        
        return {
            'statistics': stats,
            'prediction': prediction
        }
    
    def format_duration(self, seconds: float) -> str:
        """Форматировать длительность в читаемый вид"""
        if seconds < 60:
            return f"{int(seconds)} сек"
        elif seconds < 3600:
            minutes = int(seconds / 60)
            secs = int(seconds % 60)
            return f"{minutes} мин {secs} сек"
        else:
            hours = int(seconds / 3600)
            minutes = int((seconds % 3600) / 60)
            return f"{hours} ч {minutes} мин"
    
    def format_forecast_message(self, forecast: Dict) -> str:
        """Форматировать прогноз в сообщение для Telegram"""
        stats = forecast['statistics']
        prediction = forecast['prediction']
        
        message = "📊 *Прогноз отключений электричества*\n\n"
        
        # Статистика
        message += f"📈 *Статистика за {stats['period_days']} дней:*\n"
        message += f"• Всего отключений: {stats['total_outages']}\n"
        
        if stats['avg_duration_seconds'] > 0:
            message += f"• Средняя длительность: {self.format_duration(stats['avg_duration_seconds'])}\n"
            message += f"• Минимальная: {self.format_duration(stats['min_duration_seconds'])}\n"
            message += f"• Максимальная: {self.format_duration(stats['max_duration_seconds'])}\n"
        
        message += "\n"
        
        # Прогноз
        if prediction['can_predict']:
            next_outage = prediction['next_likely_outage']
            next_time = next_outage['time']
            probability = next_outage['probability']
            
            message += f"🔮 *Прогноз:*\n"
            message += f"• Наиболее вероятное отключение: {next_time.strftime('%d.%m.%Y %H:%M')}\n"
            message += f"• Вероятность: {probability:.1f}%\n"
            
            if prediction['avg_duration_seconds'] > 0:
                message += f"• Ожидаемая длительность: {self.format_duration(prediction['avg_duration_seconds'])}\n"
        else:
            message += f"⚠️ {prediction['reason']}\n"
        
        return message

