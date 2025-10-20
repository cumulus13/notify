"""
Client implementation for xnotify
"""
import sys
import socket


class NotificationClient:
    """UDP notification client"""
    
    def __init__(self, host='127.0.0.1', port=33000, logger=None):
        self.host = host
        self.port = port
        self.logger = logger
        self.socket = None
        
    def send(self, title, message):
        """
        Send notification to server
        
        Args:
            title: Notification title
            message: Notification message
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create socket if needed
            if not self.socket:
                self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                
            # Format data
            data = f"title: {title} message: {message}"
            
            # Convert to bytes for Python 3
            if sys.version_info.major == 3:
                data = bytes(data.encode('utf-8'))
                
            # Send data
            self.socket.sendto(data, (self.host, self.port))
            return True
            
        except Exception as e:
            if self.logger:
                self.logger.error(f"Failed to send notification: {e}")
            return False
            
    def close(self):
        """Close client connection"""
        if self.socket:
            self.socket.close()
            self.socket = None
            
    def __enter__(self):
        """Context manager enter"""
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()