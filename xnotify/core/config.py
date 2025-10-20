"""
Configuration manager for xnotify
"""
import os
import sys
from configset import configset


class ConfigManager:
    """Configuration management"""
    
    DEFAULT_CONFIG_LOCATIONS = [
        'notify.ini',
        os.path.join(os.path.dirname(__file__), '..', 'notify.ini'),
        os.path.expanduser('~/.config/xnotify/notify.ini'),
        '/etc/xnotify/notify.ini'
    ]
    
    def __init__(self, config_file=None):
        self.config_file = config_file or self._find_config()
        self.config = self._load_config()
        
    def _find_config(self):
        """Find configuration file"""
        for location in self.DEFAULT_CONFIG_LOCATIONS:
            if os.path.isfile(location):
                return location
        # Return default location if not found
        return self.DEFAULT_CONFIG_LOCATIONS[0]
        
    def _load_config(self):
        """Load configuration"""
        try:
            return configset(self.config_file)
        except:
            try:
                return configset.configset(self.config_file)
            except Exception as e:
                print(f"Warning: Failed to load config: {e}")
                return None
                
    def get(self, section, key, default=None):
        """
        Get configuration value
        
        Args:
            section: Configuration section
            key: Configuration key
            default: Default value if not found
            
        Returns:
            Configuration value or default
        """
        if not self.config:
            return default
            
        try:
            value = self.config.get_config(section, key)
            return value if value is not None else default
        except:
            return default
            
    def set(self, section, key, value):
        """
        Set configuration value
        
        Args:
            section: Configuration section
            key: Configuration key
            value: Value to set
        """
        if not self.config:
            return False
            
        try:
            self.config.write_config(section, key, value)
            return True
        except Exception as e:
            print(f"Failed to set config: {e}")
            return False
            
    def get_all(self):
        """Get all configuration"""
        if not self.config:
            return {}
            
        try:
            return self.config.read_all_config()
        except:
            return {}
            
    def reload(self):
        """Reload configuration"""
        self.config = self._load_config()
        
    def save(self):
        """Save configuration"""
        if not self.config:
            return False
        # Implementation depends on configset module
        return True