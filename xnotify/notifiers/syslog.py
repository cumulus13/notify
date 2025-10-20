"""
Syslog notifier implementation
"""
import os
import sys
from ..core.base import BaseNotifier

try:
    import syslogx
    SYSLOGX_AVAILABLE = True
except ImportError:
    SYSLOGX_AVAILABLE = False


class SyslogNotifier(BaseNotifier):
    """Syslog notification handler"""
    
    SEVERITY_MAP = {
        'emerg': 0, 'emergency': 0,
        'alert': 1,
        'crit': 2, 'critical': 2,
        'err': 3, 'error': 3,
        'warning': 4, 'warn': 4,
        'notice': 5,
        'info': 6, 'informational': 6,
        'debug': 7
    }
    
    FACILITY_MAP = {
        'kern': 0, 'kernel': 0,
        'user': 1,
        'mail': 2,
        'daemon': 3,
        'auth': 4,
        'syslog': 5,
        'lpr': 6,
        'news': 7,
        'uucp': 8,
        'cron': 9,
        'authpriv': 10,
        'ftp': 11,
        'local0': 16, 'local1': 17, 'local2': 18, 'local3': 19,
        'local4': 20, 'local5': 21, 'local6': 22, 'local7': 23
    }
    
    def __init__(self, config, logger):
        super().__init__(config, logger)
        self.servers = []
        self.default_severity = 'info'
        self.default_facility = 'daemon'
        self._load_config()
        
    def _load_config(self):
        """Load Syslog-specific configuration"""
        self.active = self.config.get('service', 'syslog', '1') == '1'
        
        if not SYSLOGX_AVAILABLE:
            self.logger.warning("syslogx module not available")
            self.active = False
            return
            
        # Parse servers
        servers = self.config.get('syslog', 'server', ['127.0.0.1:514'])
        if isinstance(servers, str):
            servers = [s.strip() for s in servers.split(',')]
            
        self.servers = self._parse_servers(servers)
        self.default_severity = self.config.get('syslog', 'severity', 'info')
        self.default_facility = self.config.get('syslog', 'facility', 'daemon')
        
    def _parse_servers(self, servers_config):
        """Parse server configuration"""
        parsed_servers = []
        
        for server in servers_config:
            if ':' in server:
                host, port = server.split(':')
                parsed_servers.append({
                    'host': host.strip(),
                    'port': int(port.strip())
                })
            else:
                parsed_servers.append({
                    'host': server.strip(),
                    'port': 514
                })
                
        return parsed_servers
        
    def send(self, title, message, **kwargs):
        """
        Send notification via Syslog
        
        Args:
            title: Notification title
            message: Notification message
            **kwargs: Additional parameters
                - severity: Syslog severity (default: info)
                - facility: Syslog facility (default: daemon)
                - servers: Override server list
        """
        if not self.active or not SYSLOGX_AVAILABLE:
            return False
            
        # Get parameters
        severity = kwargs.get('severity', self.default_severity)
        facility = kwargs.get('facility', self.default_facility)
        servers = kwargs.get('servers', self.servers)
        
        # Get severity and facility codes
        severity_code = self.SEVERITY_MAP.get(severity.lower(), 6)  # Default to info
        facility_code = self.FACILITY_MAP.get(facility.lower(), 3)  # Default to daemon
        
        # Combine title and message
        full_message = f"{title}: {message}"
        
        # Send to all servers
        success = True
        for server in servers:
            try:
                if SYSLOGX_AVAILABLE:
                    syslogx.syslog(
                        full_message,
                        severity_code,
                        facility_code,
                        server['host'],
                        server['port']
                    )
            except Exception as e:
                self.logger.error(f"Failed to send to syslog server {server}: {e}")
                success = False
                
        return success
        
    def get_severity_code(self, severity):
        """Get numeric severity code"""
        return self.SEVERITY_MAP.get(severity.lower(), 6)
        
    def get_facility_code(self, facility):
        """Get numeric facility code"""
        return self.FACILITY_MAP.get(facility.lower(), 3)