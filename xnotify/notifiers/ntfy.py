"""
Ntfy notifier implementation
"""
import json
import requests
from ..core.base import BaseNotifier


class NtfyNotifier(BaseNotifier):
    """Ntfy notification handler"""
    
    def __init__(self, config, logger):
        super().__init__(config, logger)
        self.servers = []
        self.default_icon = None
        self.default_priority = None
        self._load_config()
        
    def _load_config(self):
        """Load Ntfy-specific configuration"""
        self.active = self.config.get('service', 'ntfy', '0') == '1'
        
        # Parse servers
        servers = self.config.get('ntfy', 'server', 'https://ntfy.sh/')
        if isinstance(servers, str):
            if ',' in servers:
                self.servers = [s.strip() for s in servers.split(',')]
            else:
                self.servers = [servers.strip()]
        else:
            self.servers = servers
            
        # Ensure HTTP(S) prefix
        self.servers = [
            s if s.startswith('http') else f'http://{s}'
            for s in self.servers
        ]
        
        self.default_icon = self.config.get('ntfy', 'icon', None)
        self.default_priority = self.config.get('ntfy', 'priority', None)
        
    def send(self, title, message, **kwargs):
        """
        Send notification via Ntfy
        
        Args:
            title: Notification title
            message: Notification message
            **kwargs: Additional parameters
                - app: Topic name
                - icon: Icon URL
                - priority: Priority (1-5)
                - tags: List of tags
                - click: Click URL
                - attach: Attachment URL
                - filename: Attachment filename
                - action: Action buttons
                - email: Email address
                - servers: Override server list
        """
        if not self.active:
            return False
            
        # Get parameters
        topic = kwargs.get('app', 'xnotify')
        icon = kwargs.get('icon', self.default_icon)
        priority = kwargs.get('priority', self.default_priority)
        tags = kwargs.get('tags', [])
        click = kwargs.get('click', None)
        attach = kwargs.get('attach', None)
        filename = kwargs.get('filename', None)
        action = kwargs.get('action', None)
        email = kwargs.get('email', None)
        servers = kwargs.get('servers', self.servers)
        
        # Validate icon URL
        if icon and not icon.startswith('http'):
            self.logger.warning(f"Invalid icon URL: {icon}")
            icon = None
            
        # Ensure tags is list
        if tags and not isinstance(tags, list):
            tags = [str(tags)]
            
        # Prepare data
        data = {
            'topic': topic,
            'message': message,
            'title': title,
            'tags': tags,
            'priority': priority,
            'attach': attach,
            'filename': filename,
            'click': click,
            'action': action,
            'icon': icon,
        }
        
        # Remove None values
        data = {k: v for k, v in data.items() if v is not None}
        
        # Send to all servers
        success = True
        for server in servers:
            try:
                response = requests.post(
                    server,
                    data=json.dumps(data),
                    headers={'Content-Type': 'application/json'},
                    timeout=10
                )
                
                if response.status_code != 200:
                    self.logger.error(f"Ntfy server {server} returned {response.status_code}")
                    success = False
                    
            except requests.exceptions.ConnectionError:
                self.logger.error(f"Connection error to Ntfy server: {server}")
                success = False
            except Exception as e:
                self.logger.error(f"Failed to send to Ntfy server {server}: {e}")
                success = False
                
        return success
        
    def send_with_actions(self, title, message, actions, **kwargs):
        """
        Send notification with action buttons
        
        Args:
            title: Notification title
            message: Notification message
            actions: List of action dictionaries
            **kwargs: Additional parameters
        """
        kwargs['action'] = actions
        return self.send(title, message, **kwargs)
        
    def send_with_attachment(self, title, message, attachment_url, filename=None, **kwargs):
        """
        Send notification with attachment
        
        Args:
            title: Notification title
            message: Notification message
            attachment_url: URL of attachment
            filename: Optional filename
            **kwargs: Additional parameters
        """
        kwargs['attach'] = attachment_url
        if filename:
            kwargs['filename'] = filename
        return self.send(title, message, **kwargs)