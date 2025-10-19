import sys
from ctraceback import CTraceback
sys.excepthook = CTraceback
import os
from config import conf
import socket
from make_colors import make_colors
from pydebugger.debug import debug
import re
from datetime import datetime
import winsound
import traceback
# from notify import send

class Server(object):
    def __init__(self):
        super(Server, self).__init__()
        
    def server(self, host = '0.0.0.0', port = 33000, as_router = False):
        sound = ''
        active_sound = False
        if conf.get_config('sound', 'active', '1') == 1:
            active_sound = True
            sound = os.path.join(os.path.dirname(__file__), 'sound.wav')
            if not os.path.isfile(sound):
                sound = conf.get_config('sound', 'file')

        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.bind((host, port))
            print(make_colors("Server Listen On: ", 'lightwhite', 'lightblue') + make_colors(host, 'lightwhite', 'lightred') + ":" + make_colors(str(
                port), 'black', 'lightcyan') + " " + make_colors("PID:", 'lm') + " " + make_colors(str(os.getpid()), 'lw', 'm'))            
            while True:
                try:
                    #s.listen(8096) #TCP
                    #conn, addr = s.accept() #TCP
                    data, addr = s.recvfrom(8096)
                    debug(data = data)
                    if data:
                        #data = conn.recv(8096) #TCP
                        title = ''
                        message = ''
                        if hasattr(data, 'decode'):
                            data = data.decode('utf-8')
                        data_title = re.findall('.*?title:(.*?)message:', data)
                        if data_title:
                            title = data_title[0].strip()
                        data_message = re.findall('.*?message:(.*?)$', data)
                        if data_message:
                            message = data_message[0].strip()
                        date = datetime.strftime(datetime.now(), '%Y-%m-%d %H:%M:%S%f')

                        if title and message:
                            print(make_colors(date, 'lightyellow') + " " + make_colors(addr[0] + ":" + str(addr[1]), 'lw', 'm') + " - "+ make_colors(str(title), 'black', 'lightgreen') + " " + make_colors("=>", 'ly') + " " + make_colors(message, 'lightwhite', 'lightblue'))
                            if active_sound and sound:
                                winsound.PlaySound(sound, winsound.SND_ALIAS)
                            debug(as_router = as_router)
                            if as_router: send(title, message)

                        #print("data =", data)
                        #print("title =", title)
                        #print("message =", message)

                except:
                    traceback.format_exc(syslog = '0')
                    sys.exit()
        except:
            traceback.format_exc(syslog = '0')
            sys.exit()

    def client(self, title, message, host = '127.0.0.1', port = 33000):
        debug(title = title, debug = 1)
        debug(message = message, debug   = 1)
        debug(hostx = host, portx = port, debug = 1)
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            data = "title: {0} message: {1}".format(title, message)
        except:
            data = "title: {0} message: {1}".format(title.encode('utf-8'), message.encode('utf-8'))
        if sys.version_info.major == 3:
            data = bytes(data.encode('utf-8'))
        debug(data = data, debug = 1)
        s.sendto(data, (host, port))

