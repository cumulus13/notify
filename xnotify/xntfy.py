import sys
from ctraceback import CTraceback
sys.excepthook = CTraceback

from pydebugger.debug import debug
import requests
import traceback
from make_colors import make_colors
from logger import logger
import json
from config import conf

def _ntfy(data, **kwargs):
    debug(server = kwargs.get('server'))
    if kwargs.get('server'):
        if isinstance(kwargs.get('server'), list):
            for i in kwargs.get('server'):
                if not 'http' == i[:4]: i = 'http://' + i
                try:
                    a = requests.post(i, data = data)
                    debug(a = a)
                    debug(content = a.content)
                except requests.exceptions.ConnectionError:
                    return False
                except:
                    logger(str(traceback.format_exc()), conf, 'error')
                    print(traceback.format_exc())
                    return False
        else:
            try:
                a = requests.post(kwargs.get('server'), data = data)
                debug(a = a)
                debug(content = a.content)                
            except requests.exceptions.ConnectionError:
                print(make_colors("[NTFY]", 'lw', 'm') + " " + make_colors('No Internet Connection !', 'lw', 'r'))
                return False
            except:
                logger(str(traceback.format_exc()), conf, 'error')
                print(traceback.format_exc())
                return False
    return True

def ntfy(app, title, message, logfile, self_ntfy_server = None, icon = None, server = None, priority = None, tags = [], click = None, attach = None, action = None, email = None, filename = None):
    url = server or self_ntfy_server or conf.get_config('ntfy', 'server') or 'https://ntfy.sh/'
    debug(url = url)
    if "," in url:
        url = str(url).split(",")
        url = [i.strip() for i in url]
    debug(url = url)
    icon = icon or conf.get_config('ntfy', 'icon')
    if icon:
        debug(check_icon = icon[:4])
        if not 'http' == icon[:4]:
            print(make_colors("[ntfy] Invalid Icon, icon must url"))
            icon = None
    if tags:
        if not isinstance(tags, list):
            tags = [str(tags)]
    data = json.dumps(
        {
            'topic': app,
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
    )
    debug(data = data)
    try:
        a = _ntfy(data, app = app, title = title, message = message, icon = icon, priority = priority, tags = tags, click = click, attach = attach, action = action, email = email, filename = filename, server = url)
    except:
        print(make_colors("send to ntfy ERROR !, see log file.", 'lw', 'r') + " " + make_colors("'{}'".format(logfile), 'lc'))
        logger(str(traceback.format_exc()), conf, 'error')
        print(traceback.format_exc())
        return None
    
    return a
