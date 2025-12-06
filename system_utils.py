"""
Модуль для системных утилит и команд
"""
import subprocess
import platform
import psutil
import os
from typing import Dict, Optional
from config import ALLOWED_TERMINAL_COMMANDS, MAX_TERMINAL_OUTPUT


class SystemUtils:
    """Класс для системных утилит"""
    
    @staticmethod
    def get_system_info() -> Dict:
        """Получить информацию о системе"""
        try:
            # Температура CPU (для Raspberry Pi)
            cpu_temp = SystemUtils.get_cpu_temperature()
            
            # Использование CPU
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            
            # Использование памяти
            memory = psutil.virtual_memory()
            
            # Использование диска
            disk = psutil.disk_usage('/')
            
            # Загрузка системы
            uptime = SystemUtils.get_uptime()
            
            return {
                'cpu_temp': cpu_temp,
                'cpu_percent': cpu_percent,
                'cpu_count': cpu_count,
                'memory_total': memory.total,
                'memory_used': memory.used,
                'memory_percent': memory.percent,
                'disk_total': disk.total,
                'disk_used': disk.used,
                'disk_percent': disk.percent,
                'uptime': uptime,
                'platform': platform.system(),
                'hostname': platform.node()
            }
        except Exception as e:
            return {'error': str(e)}
    
    @staticmethod
    def get_cpu_temperature() -> Optional[float]:
        """Получить температуру CPU (для Raspberry Pi)"""
        try:
            # Для Raspberry Pi температура в /sys/class/thermal/thermal_zone0/temp
            if os.path.exists('/sys/class/thermal/thermal_zone0/temp'):
                with open('/sys/class/thermal/thermal_zone0/temp', 'r') as f:
                    temp = int(f.read().strip()) / 1000.0
                return temp
            return None
        except:
            return None
    
    @staticmethod
    def get_uptime() -> str:
        """Получить время работы системы в читаемом виде"""
        try:
            result = subprocess.run(['uptime'], capture_output=True, text=True, timeout=5)
            return result.stdout.strip()
        except:
            try:
                with open('/proc/uptime', 'r') as f:
                    uptime_seconds = float(f.read().split()[0])
                return f"Uptime: {uptime_seconds / 3600:.1f} hours"
            except:
                return "Unknown"
    
    @staticmethod
    def format_bytes(bytes: int) -> str:
        """Форматировать байты в читаемый вид"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes < 1024.0:
                return f"{bytes:.2f} {unit}"
            bytes /= 1024.0
        return f"{bytes:.2f} PB"
    
    @staticmethod
    def format_system_info(info: Dict) -> str:
        """Форматировать информацию о системе в сообщение"""
        if 'error' in info:
            return f"❌ Ошибка получения информации: {info['error']}"
        
        message = "💻 *Информация о системе*\n\n"
        
        message += f"🖥️ *Процессор:*\n"
        if info.get('cpu_temp'):
            message += f"• Температура: {info['cpu_temp']:.1f}°C\n"
        message += f"• Использование: {info['cpu_percent']:.1f}%\n"
        message += f"• Ядер: {info['cpu_count']}\n\n"
        
        message += f"💾 *Память:*\n"
        memory_total_gb = info['memory_total'] / (1024**3)
        memory_used_gb = info['memory_used'] / (1024**3)
        message += f"• Использовано: {memory_used_gb:.2f} GB / {memory_total_gb:.2f} GB ({info['memory_percent']:.1f}%)\n\n"
        
        message += f"💿 *Диск:*\n"
        disk_total_gb = info['disk_total'] / (1024**3)
        disk_used_gb = info['disk_used'] / (1024**3)
        message += f"• Использовано: {disk_used_gb:.2f} GB / {disk_total_gb:.2f} GB ({info['disk_percent']:.1f}%)\n\n"
        
        message += f"⏱️ *Время работы:*\n"
        message += f"• {info['uptime']}\n\n"
        
        message += f"🖥️ *Система:*\n"
        message += f"• {info['platform']}\n"
        message += f"• {info['hostname']}\n"
        
        return message
    
    @staticmethod
    def run_speedtest() -> Dict:
        """Запустить speedtest"""
        try:
            # Используем speedtest-cli если установлен
            result = subprocess.run(
                ['speedtest-cli', '--simple'],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                output = result.stdout
                return {
                    'success': True,
                    'output': output,
                    'raw': result.stdout
                }
            else:
                return {
                    'success': False,
                    'error': 'Speedtest не установлен или произошла ошибка',
                    'stderr': result.stderr
                }
        except FileNotFoundError:
            return {
                'success': False,
                'error': 'speedtest-cli не установлен. Установите: pip install speedtest-cli'
            }
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'error': 'Превышено время ожидания speedtest'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def run_terminal_command(command: str) -> Dict:
        """Выполнить команду терминала (с ограничениями безопасности)"""
        if not command:
            return {'success': False, 'error': 'Пустая команда'}
        
        # Разбиваем команду на части
        parts = command.strip().split()
        if not parts:
            return {'success': False, 'error': 'Пустая команда'}
        
        cmd_name = parts[0]
        
        # Проверяем, разрешена ли команда
        if cmd_name not in ALLOWED_TERMINAL_COMMANDS:
            return {
                'success': False,
                'error': f'Команда "{cmd_name}" не разрешена. Разрешенные команды: {", ".join(ALLOWED_TERMINAL_COMMANDS)}'
            }
        
        try:
            result = subprocess.run(
                parts,
                capture_output=True,
                text=True,
                timeout=30,
                shell=False
            )
            
            output = result.stdout + result.stderr
            
            # Ограничиваем длину вывода
            if len(output) > MAX_TERMINAL_OUTPUT:
                output = output[:MAX_TERMINAL_OUTPUT] + "\n... (вывод обрезан)"
            
            return {
                'success': True,
                'output': output,
                'returncode': result.returncode
            }
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'error': 'Превышено время ожидания выполнения команды'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

