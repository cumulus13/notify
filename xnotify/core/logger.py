"""
Logging utilities for xnotify
"""
import os
import sys
from datetime import datetime
import bitmath


class Logger:
    """Logging handler"""
    
    def __init__(self, config=None, log_file=None):
        self.config = config
        
        # Determine log file
        self.log_file = None
        
        if log_file:
            self.log_file = log_file
        elif config:
            self.log_file = config.get('LOG', 'file', None)
        
        if not self.log_file:
            self.log_file = os.path.join(
                os.path.dirname(__file__),
                '..',
                'notify.log'
            )
            
        # Get max size
        if config:
            max_size = config.get('LOG', 'max_size', None)
            if max_size:
                try:
                    self.max_size = bitmath.parse_string_unsafe(max_size).kB.value
                except:
                    self.max_size = 0
            else:
                self.max_size = 0
        else:
            self.max_size = 0
            
        self._ensure_log_file()
        
    def _ensure_log_file(self):
        """Ensure log file exists"""
        if not os.path.isfile(self.log_file):
            try:
                with open(self.log_file, 'wb'):
                    pass
            except Exception as e:
                print(f"Warning: Failed to create log file: {e}")
                
    def _check_size(self):
        """Check and rotate log file if needed"""
        if self.max_size <= 0:
            return
            
        try:
            real_size = bitmath.getsize(self.log_file).kB.value
            if real_size > self.max_size:
                try:
                    os.remove(self.log_file)
                    self._ensure_log_file()
                except Exception as e:
                    print(f"Error rotating log file: {e}")
        except:
            pass
            
    def _write(self, message, level):
        """Write to log file"""
        self._check_size()
        
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')
        log_entry = f"{timestamp} - [{level}] {message}\n"
        
        try:
            with open(self.log_file, 'ab') as f:
                if sys.version_info.major == 3:
                    f.write(bytes(log_entry, encoding='utf-8'))
                else:
                    f.write(log_entry)
        except Exception as e:
            print(f"Error writing to log: {e}")
            
    def debug(self, message):
        """Log debug message"""
        self._write(message, 'DEBUG')
        
    def info(self, message):
        """Log info message"""
        self._write(message, 'INFO')
        
    def warning(self, message):
        """Log warning message"""
        self._write(message, 'WARNING')
        
    def error(self, message):
        """Log error message"""
        self._write(message, 'ERROR')
        
    def critical(self, message):
        """Log critical message"""
        self._write(message, 'CRITICAL')
        
    def log(self, message, level='INFO'):
        """Generic log method"""
        self._write(message, level.upper())