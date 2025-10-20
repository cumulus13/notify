"""
Pushbullet notifier implementation
"""
import os
from ..core.base import BaseNotifier


class PushbulletNotifier(BaseNotifier):
    """Pushbullet notification handler"""
    
    def __init__(self, config, logger):
        super().__init__(config, logger)
        self.api_key = None
        self.client = None
        self._load_config()
        
    def _load_config(self):
        """Load Pushbullet-specific configuration"""
        self.active = self.config.get('service', 'pushbullet', '0') == '1'
        self.api_key = self.config.get('pushbullet', 'api', None)
        
        # Check environment variable
        if not self.api_key:
            self.api_key = os.environ.get('PUSHBULLET_API')
            
        if self.api_key and self.active:
            self._init_client()
            
    def _init_client(self):
        """Initialize Pushbullet client"""
        try:
            import pushbullet as PB
            self.client = PB.Pushbullet(self.api_key)
        except ImportError:
            self.logger.error("pushbullet module not found. Install with: pip install pushbullet.py")
            self.active = False
        except Exception as e:
            self.logger.error(f"Failed to initialize Pushbullet client: {e}")
            self.active = False
            
    def validate_config(self):
        """Validate Pushbullet configuration"""
        if not self.api_key:
            self.logger.warning("Pushbullet API key not configured")
            return False
        return True
        
    def send(self, title, message, **kwargs):
        """
        Send notification via Pushbullet
        
        Args:
            title: Notification title
            message: Notification message
            **kwargs: Additional parameters
                - api_key: Override API key
                - device: Target device
                - channel: Target channel
        """
        if not self.active:
            return False
            
        if not self.validate_config():
            return False
            
        # Allow API key override
        api_key = kwargs.get('api_key', self.api_key)
        if api_key != self.api_key:
            try:
                import pushbullet as PB
                client = PB.Pushbullet(api_key)
            except Exception as e:
                self.logger.error(f"Failed to use override API key: {e}")
                return False
        else:
            client = self.client
            
        if not client:
            self.logger.error("Pushbullet client not initialized")
            return False
            
        try:
            # Send notification
            device = kwargs.get('device', None)
            channel = kwargs.get('channel', None)
            
            if device:
                client.push_note(title, message, device=device)
            elif channel:
                client.push_note(title, message, channel=channel)
            else:
                client.push_note(title, message)
                
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send Pushbullet notification: {e}")
            return False
            
    def get_devices(self):
        """Get list of available devices"""
        if not self.client:
            return []
        try:
            return self.client.devices
        except:
            return []
            
    def get_channels(self):
        """Get list of available channels"""
        if not self.client:
            return []
        try:
            return self.client.channels
        except:
            return []