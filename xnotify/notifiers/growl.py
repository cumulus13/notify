"""
Growl/GNTP notifier implementation
"""
import os
import sys
import re
from gntplib import Publisher, Resource
from ..core.base import BaseNotifier
from ..utils.icons import IconManager


class GrowlNotifier(BaseNotifier):
    """Growl/GNTP notification handler"""
    
    def __init__(self, config, logger):
        super().__init__(config, logger)
        self.icon_manager = IconManager()
        self.hosts = []
        self.port = 23053
        self.timeout = 20
        self.sticky = False
        self.priority = None
        self._load_config()
        
    def _load_config(self):
        """Load Growl-specific configuration"""
        self.active = self.config.get('service', 'growl', '1') == '1'
        self.port = int(self.config.get('growl', 'port', 23053))
        self.timeout = int(self.config.get('growl', 'timeout', 20))
        self.sticky = self.config.get('growl', 'sticky', False)
        self.priority = self.config.get('growl', 'priority', None)
        
        # Parse hosts
        hosts = self.config.get('growl', 'host', '127.0.0.1')
        self.hosts = self._parse_hosts(hosts)
        
    def _parse_hosts(self, hosts_config):
        """Parse host configuration"""
        if isinstance(hosts_config, str):
            hosts_config = [h.strip() for h in re.split(',|\n', hosts_config) if h.strip()]
            
        parsed_hosts = []
        for host in hosts_config:
            if ':' in host:
                host_addr, port = host.split(':')
                parsed_hosts.append({
                    'host': host_addr.strip(),
                    'port': int(port.strip())
                })
            else:
                parsed_hosts.append({
                    'host': host.strip(),
                    'port': self.port
                })
                
        return parsed_hosts
        
    def register(self, app, events, icon=None):
        """Register application with Growl"""
        icon_resource = self._prepare_icon(icon)
        
        for host_info in self.hosts:
            try:
                publisher = Publisher(
                    app, 
                    events,
                    host=host_info['host'],
                    port=host_info['port'],
                    icon=icon_resource,
                    timeout=self.timeout
                )
                publisher.register()
            except Exception as e:
                self.logger.error(f"Failed to register with {host_info}: {e}")
                
    def send(self, title, message, **kwargs):
        """
        Send notification via Growl
        
        Args:
            title: Notification title
            message: Notification message
            **kwargs: Additional parameters
                - app: Application name
                - event: Event name
                - icon: Icon path or Resource
                - sticky: Make notification sticky
                - priority: Notification priority
                - callback: Callback function
        """
        if not self.active:
            return False
            
        app = kwargs.get('app', 'xnotify')
        event = kwargs.get('event', ['info'])
        icon = kwargs.get('icon', None)
        sticky = kwargs.get('sticky', self.sticky)
        priority = kwargs.get('priority', self.priority)
        callback = kwargs.get('callback', None)
        gntp_callback = kwargs.get('gntp_callback', None)
        
        # Ensure event is list
        if isinstance(event, str):
            event = [event]
        event = list(set(event))
        
        # Prepare icon
        icon_resource = self._prepare_icon(icon)
        
        # Get notification name
        name = event[0] if event else 'info'
        
        # Send to all hosts
        success = True
        for host_info in self.hosts:
            try:
                publisher = Publisher(
                    app,
                    event,
                    host=host_info['host'],
                    port=host_info['port'],
                    icon=icon_resource,
                    timeout=self.timeout
                )
                
                # Try to publish, register if needed
                try:
                    publisher.publish(
                        name, 
                        title, 
                        message,
                        None,
                        sticky,
                        priority,
                        icon_resource,
                        None,
                        callback,
                        gntp_callback
                    )
                except:
                    # Register and retry
                    publisher.register()
                    publisher.publish(
                        name,
                        title,
                        message,
                        None,
                        sticky,
                        priority,
                        icon_resource,
                        None,
                        callback,
                        gntp_callback
                    )
                    
            except Exception as e:
                self.logger.error(f"Failed to send to {host_info}: {e}")
                success = False
                
        return success
        
    def _prepare_icon(self, icon):
        """Prepare icon for notification"""
        if icon is None:
            return self.icon_manager.get_default_icon()
            
        if isinstance(icon, Resource):
            return icon
            
        if isinstance(icon, str):
            if os.path.isfile(icon):
                return Resource(icon)
            else:
                try:
                    return Resource(icon)
                except:
                    return self.icon_manager.get_default_icon()
                    
        return self.icon_manager.get_default_icon()