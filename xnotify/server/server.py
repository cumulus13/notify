"""
Server implementation for xnotify
"""
import os
import sys
import socket
import re
from datetime import datetime
from make_colors import make_colors

try:
    import winsound
except ImportError:
    try:
        from . import winsound_linux as winsound
    except:
        winsound = None


class NotificationServer:
    """UDP notification server"""
    
    def __init__(self, host='0.0.0.0', port=33000, config=None, logger=None, as_router=False):
        self.host = host
        self.port = port
        self.config = config
        self.logger = logger
        self.as_router = as_router
        self.socket = None
        self.running = False
        
        # Sound settings
        self.sound_active = False
        self.sound_file = None
        self._load_sound_config()
        
    def _load_sound_config(self):
        """Load sound configuration"""
        if self.config:
            self.sound_active = self.config.get('sound', 'active', '1') == '1'
            self.sound_file = self.config.get('sound', 'file', None)
            
            if not self.sound_file or not os.path.isfile(self.sound_file):
                self.sound_file = os.path.join(
                    os.path.dirname(__file__),
                    '..',
                    'sound.wav'
                )
                
    def _play_sound(self):
        """Play notification sound"""
        if not self.sound_active or not self.sound_file:
            return
            
        if not os.path.isfile(self.sound_file):
            return
            
        try:
            if winsound:
                winsound.PlaySound(self.sound_file, winsound.SND_ALIAS)
        except Exception as e:
            if self.logger:
                self.logger.error(f"Failed to play sound: {e}")
                
    def start(self):
        """Start the server"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.socket.bind((self.host, self.port))
            self.running = True
            
            print(make_colors("Server Listen On: ", 'lightwhite', 'lightblue') +
                  make_colors(self.host, 'lightwhite', 'lightred') + ":" +
                  make_colors(str(self.port), 'black', 'lightcyan') + " " +
                  make_colors("PID:", 'lm') + " " +
                  make_colors(str(os.getpid()), 'lw', 'm'))
                  
            self._listen()
            
        except Exception as e:
            print(f"Failed to start server: {e}")
            self.stop()
            
    def stop(self):
        """Stop the server"""
        self.running = False
        if self.socket:
            self.socket.close()
            
    def _listen(self):
        """Listen for incoming notifications"""
        while self.running:
            try:
                data, addr = self.socket.recvfrom(8096)
                self._handle_notification(data, addr)
            except Exception as e:
                if self.running:
                    if self.logger:
                        self.logger.error(f"Error in server loop: {e}")
                break
                
    def _handle_notification(self, data, addr):
        """Handle incoming notification"""
        try:
            # Decode data
            if hasattr(data, 'decode'):
                data = data.decode('utf-8')
                
            # Parse title and message
            title = ''
            message = ''
            
            data_title = re.findall('.*?title:(.*?)message:', data)
            if data_title:
                title = data_title[0].strip()
                
            data_message = re.findall('.*?message:(.*?)$', data)
            if data_message:
                message = data_message[0].strip()
                
            if not title or not message:
                return
                
            # Log notification
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')
            print(make_colors(timestamp, 'lightyellow') + " " +
                  make_colors(f"{addr[0]}:{addr[1]}", 'lw', 'm') + " - " +
                  make_colors("title =>", 'black', 'lightgreen') + " " +
                  make_colors(str(title), 'lightgreen') + " " +
                  make_colors("message =>", 'lightwhite', 'lightblue') + " " +
                  make_colors(message, 'lightblue'))
                  
            # Play sound
            self._play_sound()
            
            # Route to notifiers if configured
            if self.as_router:
                self._route_notification(title, message)
                
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error handling notification: {e}")
                
    def _route_notification(self, title, message):
        """Route notification to configured notifiers"""
        try:
            from ..core.base import NotificationManager
            manager = NotificationManager(self.config)
            manager.send(title, message)
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error routing notification: {e}")