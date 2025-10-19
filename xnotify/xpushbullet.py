import sys
import ctraceback
sys.excepthook = ctraceback.CTraceback

from pydebugger.debug import debug
import os, sys
from make_colors import make_colors
import traceback
from config import conf
import pushbullet as PB
from logger import logger

def pushbullet(title = None, message = None, api = None, debugx = False, pushbullet_api = None, active_pushbullet = False, self_title = None, self_message = None, self_logfile = None):
    if debugx: os.environ.update({'DEBUG': '1',})
    api = api or pushbullet_api or conf.get_config('pushbullet', 'api')
    title = title or self_title or conf.get_config('pushbullet', 'title')
    message = message or self_message or conf.get_config('pushbullet', 'message')
    if not api:
        if os.getenv('DEBUG') == '1':
            print(make_colors("[Pushbullet]", 'lightwhite', 'lightred') + " " + make_colors('API not Found', 'lightred', 'lightwhite'))
        return False
    debug(cls_active_pushbullet = active_pushbullet)
    debug(cls_conf_get_config = conf.get_config('service', 'pushbullet', value = 0))
    debug(os_getenv_PUSHBULLET = os.getenv('PUSHBULLET'))

    if active_pushbullet or conf.get_config('service', 'pushbullet', value = 0) in [1, "1", True] or os.getenv('PUSHBULLET') == '1':
        try:
            pb = PB.Pushbullet(api)
            pb.push_note(title, message)
            if os.getenv('DEBUG'): os.environ.pop('DEBUG')
            return True
        except:
            ctraceback.CTraceback(*sys.exc_info())
            logger(str(traceback.format_exc(growl = 0, syslog = 0)), conf, 'error')                
            print("send to pushbullet ERROR !, see log file. '{}'".format(self_logfile))                
            if os.getenv('DEBUG') == '1':
                print(make_colors("ERROR [PUSHBULLET]:", 'lightwhite', 'lightred', 'blink'))
                print(make_colors(traceback.format_exc(), 'lightred', 'lightwhite'))
            if os.getenv('DEBUG') == '1':
                print(make_colors("[Pushbullet]", 'lightwhite', 'lightred') + " " + make_colors('sending error', 'lightred', 'lightwhite'))
            if os.getenv('DEBUG'): os.environ.pop('DEBUG')
            return False
    #else:
        #print(make_colors("[PUSHBULLET]", 'lightwhite', 'lightred') + " " + make_colors('warning: Pushbullet is set True but not active, please change config file to true or 1 or set TRACEBACK_PUSHBULLET=1 to activate !', 'lightred', 'lightyellow'))
    if os.getenv('DEBUG'): os.environ.pop('DEBUG').s
    return False            

