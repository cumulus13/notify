"""
Base notification class for xnotify
"""
import os
import sys
from datetime import datetime
from .config import ConfigManager
from .logger import Logger


class BaseNotifier:
    """Base class for all notifiers"""
    
    def __init__(self, config_manager=None, logger=None):
        self.config = config_manager or ConfigManager()
        self.logger = logger or Logger()
        self.active = False
        
    def is_active(self):
        """Check if notifier is active"""
        return self.active
        
    def enable(self):
        """Enable this notifier"""
        self.active = True
        
    def disable(self):
        """Disable this notifier"""
        self.active = False
        
    def send(self, title, message, **kwargs):
        """Send notification - to be implemented by subclasses"""
        raise NotImplementedError("Subclass must implement send()")
        
    def validate_config(self):
        """Validate configuration - to be implemented by subclasses"""
        return True


class NotificationManager:
    """Main notification manager"""
    
    def __init__(self, config_file=None):
        self.config = ConfigManager(config_file)
        self.logger = Logger(self.config)
        self.notifiers = {}
        self._load_notifiers()
        
    def _load_notifiers(self):
        """Load all available notifiers"""
        from ..notifiers import (
            GrowlNotifier, 
            PushbulletNotifier,
            NMDNotifier,
            NtfyNotifier,
            SyslogNotifier
        )
        
        self.notifiers = {
            'growl': GrowlNotifier(self.config, self.logger),
            'pushbullet': PushbulletNotifier(self.config, self.logger),
            'nmd': NMDNotifier(self.config, self.logger),
            'ntfy': NtfyNotifier(self.config, self.logger),
            'syslog': SyslogNotifier(self.config, self.logger)
        }
        
    def send(self, title, message, notifiers=None, **kwargs):
        """
        Send notification through specified notifiers
        
        Args:
            title: Notification title
            message: Notification message
            notifiers: List of notifier names to use (None = use all active)
            **kwargs: Additional parameters for notifiers
        """
        if notifiers is None:
            notifiers = [name for name, notifier in self.notifiers.items() 
                        if notifier.is_active()]
        
        results = {}
        for name in notifiers:
            if name in self.notifiers:
                try:
                    result = self.notifiers[name].send(title, message, **kwargs)
                    results[name] = result
                except Exception as e:
                    self.logger.error(f"Error sending via {name}: {str(e)}")
                    results[name] = False
                    
        return results
        
    def enable_notifier(self, name):
        """Enable a specific notifier"""
        if name in self.notifiers:
            self.notifiers[name].enable()
            
    def disable_notifier(self, name):
        """Disable a specific notifier"""
        if name in self.notifiers:
            self.notifiers[name].disable()