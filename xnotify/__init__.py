"""
xnotify - Cross-platform notification system

A unified notification system supporting multiple notification services:
- Growl/GNTP
- Pushbullet
- NotifyMyDevice (NMD)
- Ntfy
- Syslog

Author: LICFACE <licface@yahoo.com>
"""

__version__ = '2.0.0'
__author__ = 'LICFACE'
__email__ = 'licface@yahoo.com'

from .core.base import NotificationManager, BaseNotifier
from .core.config import ConfigManager
from .core.logger import Logger

from .notifiers.growl import GrowlNotifier
from .notifiers.pushbullet import PushbulletNotifier
from .notifiers.nmd import NMDNotifier
from .notifiers.ntfy import NtfyNotifier
from .notifiers.syslog import SyslogNotifier

from .server.server import NotificationServer
from .server.client import NotificationClient

from .cli import CLI, main


# Convenience class for backward compatibility
class notify:
    """
    Main notification class for backward compatibility
    
    Usage:
        # Simple notification
        n = notify('MyApp')
        n.send('Title', 'Message')
        
        # With specific notifiers
        n = notify('MyApp', growl=True, pushbullet=True)
        n.send('Title', 'Message')
        
        # Direct methods
        notify.growl('MyApp', 'Event', 'Title', 'Message')
        notify.pushbullet('Title', 'Message', api='your_api_key')
    """
    
    _manager = None
    
    def __init__(self, app='xnotify', config_file=None, **kwargs):
        """
        Initialize notification handler
        
        Args:
            app: Application name
            config_file: Path to configuration file
            **kwargs: Additional options
        """
        self.app = app
        self.config = ConfigManager(config_file)
        self.manager = NotificationManager(self.config)
        
        # Store as class variable for class methods
        notify._manager = self.manager
        
        # Enable/disable notifiers based on kwargs
        if kwargs.get('growl', False):
            self.manager.enable_notifier('growl')
        if kwargs.get('pushbullet', False):
            self.manager.enable_notifier('pushbullet')
        if kwargs.get('nmd', False):
            self.manager.enable_notifier('nmd')
        if kwargs.get('ntfy', False):
            self.manager.enable_notifier('ntfy')
        if kwargs.get('syslog', False):
            self.manager.enable_notifier('syslog')
            
    def send(self, title, message, **kwargs):
        """
        Send notification
        
        Args:
            title: Notification title
            message: Notification message
            **kwargs: Additional parameters
            
        Returns:
            Dictionary of results per notifier
        """
        kwargs['app'] = kwargs.get('app', self.app)
        return self.manager.send(title, message, **kwargs)
        
    @classmethod
    def growl(cls, app, event, title, message, **kwargs):
        """Send Growl notification"""
        if not cls._manager:
            cls._manager = NotificationManager()
        kwargs['app'] = app
        kwargs['event'] = event
        return cls._manager.notifiers['growl'].send(title, message, **kwargs)
        
    @classmethod
    def pushbullet(cls, title, message, api=None, **kwargs):
        """Send Pushbullet notification"""
        if not cls._manager:
            cls._manager = NotificationManager()
        if api:
            kwargs['api_key'] = api
        return cls._manager.notifiers['pushbullet'].send(title, message, **kwargs)
        
    @classmethod
    def nmd(cls, title, message, api=None, **kwargs):
        """Send NMD notification"""
        if not cls._manager:
            cls._manager = NotificationManager()
        if api:
            kwargs['api_key'] = api
        return cls._manager.notifiers['nmd'].send(title, message, **kwargs)
        
    @classmethod
    def ntfy(cls, app, title, message, **kwargs):
        """Send Ntfy notification"""
        if not cls._manager:
            cls._manager = NotificationManager()
        kwargs['app'] = app
        return cls._manager.notifiers['ntfy'].send(title, message, **kwargs)
        
    @classmethod
    def syslog(cls, title, message, **kwargs):
        """Send Syslog notification"""
        if not cls._manager:
            cls._manager = NotificationManager()
        return cls._manager.notifiers['syslog'].send(title, message, **kwargs)
        
    @classmethod
    def server(cls, host='0.0.0.0', port=33000, as_router=False, config=None):
        """Start notification server"""
        config = config or ConfigManager()
        server = NotificationServer(host, port, config, as_router=as_router)
        try:
            server.start()
        except KeyboardInterrupt:
            print("\nShutting down server...")
            server.stop()
            
    @classmethod
    def client(cls, title, message, host='127.0.0.1', port=33000):
        """Send notification via client"""
        client = NotificationClient(host, port)
        result = client.send(title, message)
        client.close()
        return result


__all__ = [
    # Version info
    '__version__',
    '__author__',
    '__email__',
    
    # Main classes
    'NotificationManager',
    'BaseNotifier',
    'ConfigManager',
    'Logger',
    
    # Notifiers
    'GrowlNotifier',
    'PushbulletNotifier',
    'NMDNotifier',
    'NtfyNotifier',
    'SyslogNotifier',
    
    # Server/Client
    'NotificationServer',
    'NotificationClient',
    
    # CLI
    'CLI',
    'main',
    
    # Backward compatibility
    'notify',
]