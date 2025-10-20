"""
NotifyMyDevice (NMD) notifier implementation
"""
import os
import requests
import warnings
from ..core.base import BaseNotifier

warnings.filterwarnings("ignore")


class NMDNotifier(BaseNotifier):
    """NotifyMyDevice notification handler"""
    
    NMD_URL = "https://www.notifymydevice.com/push"
    
    def __init__(self, config, logger):
        super().__init__(config, logger)
        self.api_key = None
        self.timeout = 3
        self._load_config()
        
    def _load_config(self):
        """Load NMD-specific configuration"""
        self.active = self.config.get('service', 'nmd', '0') == '1'
        self.api_key = self.config.get('nmd', 'api', None)
        self.timeout = int(self.config.get('nmd', 'timeout', 3))
        
        # Check environment variable
        if not self.api_key:
            self.api_key = os.environ.get('NMD_API')
            
    def validate_config(self):
        """Validate NMD configuration"""
        if not self.api_key:
            self.logger.warning("NMD API key not configured")
            return False
        return True
        
    def send(self, title, message, **kwargs):
        """
        Send notification via NotifyMyDevice
        
        Args:
            title: Notification title
            message: Notification message
            **kwargs: Additional parameters
                - api_key: Override API key
                - timeout: Request timeout
        """
        if not self.active:
            return False
            
        if not self.validate_config():
            return False
            
        # Allow API key override
        api_key = kwargs.get('api_key', self.api_key)
        timeout = kwargs.get('timeout', self.timeout)
        
        # Prepare data
        data = {
            "ApiKey": api_key,
            "PushTitle": title,
            "PushText": message
        }
        
        try:
            # Try with SSL verification
            response = requests.post(
                self.NMD_URL,
                data=data,
                timeout=timeout
            )
            
            if response.status_code == 200:
                return True
            else:
                self.logger.error(f"NMD returned status code: {response.status_code}")
                return False
                
        except requests.exceptions.ConnectionError:
            self.logger.error("Connection error to NMD server")
            
            # Retry without SSL verification
            try:
                response = requests.post(
                    self.NMD_URL,
                    data=data,
                    timeout=timeout,
                    verify=False
                )
                
                if response.status_code == 200:
                    return True
                else:
                    self.logger.error(f"NMD returned status code: {response.status_code}")
                    return False
                    
            except Exception as e:
                self.logger.error(f"Failed to send NMD notification: {e}")
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to send NMD notification: {e}")
            return False