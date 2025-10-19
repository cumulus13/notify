#!/usr/bin/env python2
from __future__ import print_function
import sys, os
import ctraceback
sys.excepthook = ctraceback.CTraceback
import argparse
from configset import configset
import pushbullet as PB
#import sendgrowl
from gntplib import Publisher, Resource
# if os.environ.get('DEBUG') or os.environ.get('DEBUG_SERVER'):
from pydebugger.debug import debug
# else:
#     def debug(*args, **kwargs):
#         return ''
from make_colors import make_colors
import argparse
import traceback
import requests
import re
import json
from multiprocessing import Process, Pool
if sys.platform == 'win32':
    import winsound
else:
    try:
        from . import winsound_linux as winsound
    except:
        import winsound_linux as winsound
from datetime import datetime
import socket
import bitmath
import mimetypes

#sys.exc_info = traceback.format_exception
SYSLOGX = False
try:
    from . import syslogx
    SYSLOGX = True
except:
    try:
        import syslogx
    except:
        pass

try:
    from .logger import logger
    from .xntfy import _ntfy, ntfy
    from .xpushbullet import pushbullet
    from .config import conf
    from .server import Server
    from .make_icon import makeicon
    
except:
    from logger import logger
    from xntfy import _ntfy, ntfy
    from xpushbullet import pushbullet
    from config import conf
    from server import Server
    from make_icon import makeicon

server = Server().server
client = Server().client

class notify(object):

    '''
        Notification handle suport Growl, NMD, NTFY, Pushbullet, Local notification
    '''

    title = ""
    app = ""
    event = ""
    message = ""
    host = "127.0.0.1"
    port = 23053
    timeout = 10
    icon = None
    
    active_growl = False
    active_pushbullet = False
    active_nmd = False
    active_ntfy = False
    active_snarl = False
    
    pushbullet_api = False
    nmd_api = False
    
    gntp_callback = None
    ntfy_server = None
    sticky = False
    priority = 0
    
    syslog = False
    syslog_server = []
    server_as_router = False

    events = []
    ntfy_icon = ""
    
    logfile = os.path.join(os.path.dirname(os.path.realpath(__file__)), "notify.log")
    
    growl_pool = Pool(processes = 1)
    pushbullet_pool = Pool(processes = 1)
    ntfy_pool = Pool(processes = 1)
    nmd_pool = Pool(processes = 1)
    syslog_pool = Pool(processes = 1)
    snarl_poll = Pool(processes = 1)

    configname = os.path.join(os.path.dirname(__file__), 'notify.ini')
    if os.path.isfile('notify.ini'):
        configname = 'notify.ini'
    try:
        conf = configset(configname)
    except:
        conf = configset.configset(configname)

    def __init__(self, app, event = None, title = None, message = None, host = None, port = None, timeout = None, icon = None, active_pushbullet = True, active_growl    = True, active_nmd = True, pushbullet_api = None, nmd_api = None, direct_run = False, callback = None, gntp_callback = None, active_ntfy = True, ntfy_server = None, sticky = False, priority = None, ntfy_icon = '', syslog = True, syslog_server = [], debugx = False, server_host = None, server_port = None, to_server_only = None, message_color = None, syslog_severity = None, syslog_facility = None, **kwargs):
        super(notify, self)
        self.process = []
        self.title = title or 'xnotify'
        notify.title = title or notify.title
        debug(self_title = self.title)
        
        self.app = app or 'xnotify'
        debug(self_app = self.app)
        notify.app = app or 'xnotify'
        
        if isinstance(event, str) and event:
            notify.event.append(event)
        elif isinstance(event, list) and event:
            notify.event += event
            notify.event = list(set(notify.event))
        
        self.event = notify.event or []
        debug(self_event = self.event)
        
        self.message = message or notify.message
        debug(self_message = self.message)
        
        self.host = host or notify.host
        self.port = port or notify.port
        self.timeout = timeout or notify.timeout
        self.icon = icon or notify.icon
        self.active_growl = active_growl or self.conf.get_config('service', 'growl', '1') or notify.active_growl
        self.active_pushbullet = active_pushbullet or self.conf.get_config('service', 'pushbullet', '1') or notify.active_pushbullet
        self.active_nmd = active_nmd or self.conf.get_config('service', 'nmd', '1') or notify.active_nmd
        self.active_ntfy = active_ntfy or notify.active_ntfy
        self.pushbullet_api = pushbullet_api or notify.pushbullet_api or self.conf.get_config('pushbullet', 'api')
        self.nmd_api = nmd_api or notify.nmd_api or self.conf.get_config('nmd', 'api')
        self.gntp_callback = gntp_callback or notify.gntp_callback
        self.ntfy_server = ntfy_server or notify.ntfy_server
        self.sticky = sticky or notify.sticky or self.conf.get_config('growl', 'sticky') or False
        self.priority = priority or notify.priority or self.conf.get_config('growl', 'priority') or None
        self.ntfy_icon = ntfy_icon or notify.ntfy_icon
        self.syslog = syslog or notify.syslog
        self.syslog_server = syslog_server or notify.syslog_server or ['127.0.0.1:514']

        self.configname = os.path.join(os.path.dirname(__file__), 'notify.ini')
        if os.path.isfile('notify.ini'): self.configname = 'notify.ini'

        try:
            self.conf = configset(self.configname)
        except:                
            #from importlib import util
            #spec = util.spec_from_file_location("configset", os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), "configset\\configset.py"))
            #configset = util.module_from_spec(spec)
            #sys.modules['configset'] = configset
            #spec.loader.exec_module(configset)
            logger(str(traceback.format_exc()), self.conf, 'error')
            self.conf = configset.configset(self.configname)
        
        if self.title and self.message and self.app and self.event:
            debug(self_app = self.app)
            self.send(self.app, self.event, self.title, self.message, self.event, self.host, self.port, self.timeout, self.icon, self.pushbullet_api, self.nmd_api, self.active_growl, self.active_pushbullet, self.active_nmd, self.active_ntfy, debugx, callback, self.gntp_callback, self.ntfy_server, self.sticky, self.priority, self.ntfy_icon, self.syslog, self.syslog_server, server_host, server_port, to_server_only, message_color, syslog_severity, syslog_facility, **kwargs)
            
        debug(self_app = self.app)
        debug(self_icon = self.icon)

    @classmethod
    def register(self, app, event, iconpath, timeout=20):
        '''
            Growl only
        '''        
        debug(app = app)
        debug(event = event)
        debug(iconpath = iconpath)
        debug(timeout = timeout)

        host = self.host or '127.0.0.1'
        port = self.port or 23053

        publisher = Publisher(app, event, host = self.host, port = self.port, icon = iconpath, timeout = timeout)
        publisher.register()

    @classmethod
    def set_config(cls, configfile):
        if os.path.isfile(configfile):
            cls.conf = configset(configfile)
            return cls.conf

    @classmethod
    def growl(cls, app, name = 'info', title = 'xnotify', message = '', event = [], host = None, timeout = None, icon = None, gntp_callback = None, callback = None, sticky = False, priority = None, **kwargs):
        #os.environ.update({'DEBUG': '1',})
        title = title or cls.title or cls.conf.get_config('growl', 'title')
        app = app or cls.app or cls.conf.get_config('growl', 'app')
        debug(app = app) 
        message = message or cls.message
        event = event or cls.event or cls.conf.get_config('growl', 'event')
        host = host or cls.host or cls.conf.get_config('growl', 'host') or ['127.0.0.1']
        #port = port or cls.port or cls.conf.get_config('growl', 'port') or 23053
        sticky = sticky or cls.sticky or cls.conf.get_config('growl', 'sticky') or False
        priority = priority or cls.priority or cls.conf.get_config('growl', 'priority') or None
        timeout = timeout or cls.timeout or cls.conf.get_config('growl', 'timeout')
        icon = icon or cls.icon or notify.icon or cls.conf.get_config('growl', 'icon')
        debug(icon = icon)
        if icon and not isinstance(icon, Resource):
            if not os.path.isfile(icon):
                try:
                    icon = Resource(icon)
                except:
                    ctraceback.CTraceback(*sys.exc_info())
                    if os.getenv('TRACEBACK') == '1':
                        print(make_colors(traceback.format_exc(), 'lw', 'r'))
            debug(icon = icon)
        elif icon and isinstance(icon, Resource):
            pass
        # else:   
        #     icon = makeicon
        #     debug(icon = icon)

        debug(icon = icon)
        debug(host = host)
        debug(event = event)

        if not event and name:
            event = [name]
        if event and not isinstance(event, list): event = [event]
        if name and event and isinstance(event, list) and not name in event:
            event.append(name)

        HOSTS = []

        debug(host_1 = host)
        if host and isinstance(host, str):
            host = list(filter(None, [i.split()[0] for i in re.split(",|\n", host)]))
            debug(host_2 = host)
        if host and isinstance(host, bytes):
            host = list(filter(None, [i.split()[0] for i in re.split(",|\n", host.decode('utf-8'))]))
            debug(host_3 = host)  
        if host and isinstance(host, list):
            for h in host:
                if ":" in h:
                    ho, po = h.split(":")
                    ho = ho.strip()
                    po = po.strip()
                    if po and po.isdigit() and ho:
                        HOSTS.append({'host': ho, 'port': int(po),})
                    elif ho:
                        HOSTS.append({'host': ho, 'port': 23053,})
                else:
                    HOSTS.append({'host': h, 'port': 23053,})


        debug(is_growl_active = cls.conf.get_config('service', 'growl'))

        debug(HOSTS = HOSTS)
        debug(event = event)
        
        if not name and isinstance(event, list):
            name = event[0]

        if cls.conf.get_config('service', 'growl', 0) == 1 or cls.conf.get_config('service', 'growl', 0) == "1" or os.getenv('XNOTIFY_GROWL') == '1' or os.getenv('GROWL') == '1' or os.getenv('NOTIFY_GROWL') == '1'or cls.active_growl:

            #growl = sendgrowl.Growl(app, EVENT, icon)
            error = False
            debug(app = app)
            debug(event = event)
            debug(title = title)
            debug(message = message)
            debug(icon = icon)
            debug(name = name)
            debug(timeout = timeout)
            debug(gntp_callback = gntp_callback)
            #debug(growl_file = sendgrowl.__file__)

            for HOST in HOSTS:
                debug(HOST = HOST)
                try:
                    debug(event = event)
                    debug(icon = icon)
                    publisher = Publisher(app, event, host = HOST['host'], port = HOST['port'], icon = icon or makeicon(), timeout = timeout)
                    publisher.publish(name, title, message, None, sticky, priority, icon, None, callback, gntp_callback, **kwargs)
                except:
                    try:
                        debug(event = event)
                        debug(icon = icon)
                        publisher = Publisher(app, event, host = HOST['host'], port = HOST['port'], icon = icon or makeicon(), timeout = timeout)
                        publisher.register()
                        publisher.publish(name, title, message, None, sticky, priority, icon, None, callback, gntp_callback, **kwargs)
                    except:
                        ctraceback.CTraceback(*sys.exc_info())
                        if os.getenv('TRACEBACK'): print(traceback.format_exc())
                        print(make_colors("ERROR:", 'lw', 'r'), f"{make_colors('Cant send', 'lw', 'bl')} {make_colors('notify', 'b', 'ly')} {make_colors('to GROWL !', 'b', 'lg')} {make_colors(HOST, 'lw', 'm')}")
                        error = True
            if error:
                return False    
            return True
        else:
            print(make_colors("[GROWL]", 'lightwhite', 'lightred') + " " + make_colors('warning: Growl is set True but not active, please change config file to true or 1 or set GROWL=1 to activate !', 'lightred', 'lightyellow'))
            #os.environ.pop('DEBUG')
        return False            

    @classmethod
    def nmd(cls, title = None, message = None, api = None, debugx = True, timeout = 3):
        if os.getenv('DEBUG'): os.environ.update({'DEBUG': '1',})

        import warnings
        warnings.filterwarnings("ignore")
        url = "https://www.notifymydevice.com/push"#?ApiKey={0}&PushTitle={1}&PushText={2}"
        debug(url_nmd = url)
        api = api or cls.nmd_api or cls.conf.get_config('nmd', 'api')
        debug(api = api)
        title = title or cls.title or cls.conf.get_config('nmd', 'title')
        debug(title = title)
        message = message or cls.message or cls.conf.get_config('nmd', 'message')
        debug(message = message)
        if not api:
            print(make_colors("[NMD]", 'lightwhite', 'lightred') + " " + make_colors('API not Found', 'lightred', 'lightwhite'))
            return False
        data = {"ApiKey": api, "PushTitle": title,"PushText": message}
        debug(data = data)
        debug(cls_active_nmd = cls.active_nmd)
        debug(service_nmd_config = cls.conf.get_config('service', 'nmd', value = 0))
        if os.getenv('NMD') == '1': cls.active_nmd = True
        if cls.active_nmd or cls.conf.get_config('service', 'nmd', value = 0) == 1 or cls.conf.get_config('service', 'nmd', value = 0) == "1":
            try:
                a = requests.post(url, data = data, timeout = timeout)
                return a
            except:
                ctraceback.CTraceback(*sys.exc_info())
                try:
                    a = requests.post(url, data = data, timeout = timeout, verify = False)
                    debug(a = a)
                    debug(a_content = a.content)
                    if os.getenv('DEBUG'): os.environ.pop('DEBUG')
                    return a
                except:
                    ctraceback.CTraceback(*sys.exc_info())
                    cls.logger(str(traceback.format_exc(growl = 0, syslog = 0)), cls.conf, 'error')                

                    if os.getenv('DEBUG') == '1' or os.getenv('TRACEBACK') == '1':
                        print("send to NMD ERROR !, see log file. '{}'".format(cls.logfile))
                        print(make_colors("ERROR [NMD]:", 'lightwhite', 'lightred', 'blink'))
                        print(make_colors(traceback.format_exc(), 'lightred', 'lightwhite'))
                    else:
                        traceback.format_exc()
                    if os.getenv('DEBUG') == '1':
                        print(make_colors("[NMD]", 'lightwhite', 'lightred') + " " + make_colors('sending error', 'lightred', 'lightwhite'))
                    if os.getenv('DEBUG'): os.environ.pop('DEBUG')
                    return False
        else:
            if os.getenv('DEBUG') == '1':
                print(make_colors("[NMD]", 'lightwhite', 'lightred') + " " + make_colors('warning: NMD is set True but not active, please change config file to true or 1 or set TRACEBACK_NMD=1 to activate !', 'lightred', 'lightyellow'))
            if os.getenv('DEBUG'): os.environ.pop('DEBUG')
            return False

    @classmethod
    def notify(cls, *args, **kwargs):
        return cls.send(*args, **kwargs)

    @classmethod
    def send(cls, app = None, name = None, title = "this is title", message = "this is message", event = None, host = None, port = None, timeout = None, icon = None, pushbullet_api = None, nmd_api = None, growl = True, pushbullet = False, nmd = False, ntfy = True, debugx = False, callback = None, gntp_callback = None, ntfy_servers = None, sticky = False, priority = None, ntfy_icon = '', syslog = True, syslog_server = None, server_host = None, server_port = None, to_server_only = False, message_color = None, syslog_severity = 'info', syslog_facility = 'daemon', **kwargs):
        if debugx: os.environ.update({'DEBUG': '1',})
        
        if isinstance(name, list) and len(name) > 0: name = name[0]
        debug(title = title, debug = 1)
        debug(meesage_colors = message_color, debug = 1)
        debug(message = message, debug = 1)
        debug(cls_server_as_router = cls.server_as_router)
        if not cls.server_as_router:
            client(title, (message_color or message))
        if to_server_only:
            return True
        p1 = p2 = p3 = p4 = None
        debug(ntfy_servers = ntfy_servers)
        debug(host = host)
        debug(title = title)
        title = title or cls.title or 'xnotify'
        debug(title = title)
        message = message or cls.message
        debug(cls_app = cls.app)
        app = app or cls.app or 'xnotify'
        debug(app = app)
        debug(event = event)
        debug(cls_event = cls.event)
        if not isinstance(event, list) and event: event = [event]
        if not isinstance(cls.event, list) and cls.event: cls.event = [cls.event]
        if event and cls.event:
            event += cls.event
            event = list(set(event))
            debug(event = event)
        else:
            event = event or cls.event or []
            debug(event = event)
        if isinstance(event, list) and name and isinstance(name, str or bytes) and name not in event: event.append(name)
        debug(event = event)
        debug(host = host)
        port = port or cls.port or 5432
        timeout = timeout or cls.timeout or 20
        icon = icon or cls.icon
        debug(cls_icon = cls.icon)
        debug(icon = icon)
        pushbullet_api = pushbullet_api or cls.pushbullet_api or cls.conf.get_config('pushbullet', 'api')
        nmd_api = nmd_api or cls.nmd_api or cls.conf.get_config('nmd', 'api')
        sticky = sticky or cls.sticky
        ntfy_icon = ntfy_icon or cls.ntfy_icon
        debug(cls_syslog = cls.syslog)
        syslog = syslog or cls.syslog
        syslog_server = syslog_server or cls.syslog_server 
        syslog_server = [syslog_server] if not isinstance(syslog_server, list) and syslog_server else [] if not syslog_server else syslog_server
        server_host = server_host or '0.0.0.0'
        server_port = server_port or 33000

        if pushbullet: cls.active_pushbullet = True
        if growl: cls.active_growl = True
        if nmd: cls.active_nmd = True
        if ntfy: cls.active_ntfy = True

        debug(is_ntfy_enable = (ntfy and (cls.conf.get_config('service', 'ntfy', '0') == '1' or cls.conf.get_config('service', 'ntfy', '0') == 1)) or os.getenv('NTFY') == '1')

        if os.getenv('XNOTIFY_DEBUG') == '1': print("[XNOTIFY_DEBUG]", "growl:", (growl and (cls.conf.get_config('service', 'growl', '1') == '1' or cls.conf.get_config('service', 'growl', '1') == 1)) or os.getenv('GROWL') == '1')

        if (growl and (cls.conf.get_config('service', 'growl', '1') == '1' or cls.conf.get_config('service', 'growl', '1') == 1)) or os.getenv('GROWL') == '1':
            if os.getenv('XNOTIFY_DEBUG') == '1': print("[XNOTIFY_DEBUG]", 'send to growl ...')
            debug(title = title)
            debug(app = app)
            debug(event = event)
            debug(message = message)
            debug(host = host)
            debug(port = port)
            debug(gntp_callback = gntp_callback)
            debug(icon = icon)

            #cls.growl(app, name, title, message, event, host, timeout, icon, gntp_callback, callback, sticky, priority, **kwargs)

            if p1 and hasattr(p1, 'pid') and p1.is_alive():
                try:
                    p1.terminate()
                except:
                    pass
            try:
                p1 = Process(target = cls.growl, args = (app, name, title, message, event, host, timeout, icon, gntp_callback, callback, sticky, priority), kwargs = kwargs)
                p1.start()
            except:
                ctraceback.CTraceback(*sys.exc_info())
                cls.logger(traceback.format_exc(growl = 0, syslog = 0), cls.conf, 'error')
                print("error send message to growl ! [see log file !]")
                if os.getenv('TRACEBACK') == '1':
                    print(traceback.format_exc())
                if os.getenv('XNOTIFY_DEBUG') == '1': print("[XNOTIFY_DEBUG]", make_colors("growl error:", 'lw', 'r') + " " + make_colors(traceback.format_exc(), 'lw', 'r'))

        if os.getenv('XNOTIFY_DEBUG') == '1': print("[XNOTIFY_DEBUG]", "pushbullet:", (pushbullet and (cls.conf.get_config('service', 'pushbullet', '0') == '1' or cls.conf.get_config('service', 'pushbullet', '0') == 1)) or os.getenv('PUSHBULLET') == '1')
        debug(pushbullet = pushbullet)

        if (pushbullet or (cls.conf.get_config('service', 'pushbullet', '0') == '1' or cls.conf.get_config('service', 'pushbullet', '0') == 1)) or os.getenv('PUSHBULLET') == '1':
            if os.getenv('XNOTIFY_DEBUG') == '1': print("[XNOTIFY_DEBUG]", "send to pushbullet ...")
            if pushbullet_api or cls.conf.get_config('pushbullet', 'api'):
                cls.pushbullet(title, message, pushbullet_api, debugx, cls.pushbullet_api, cls.active_pushbullet, cls.title, cls.message, cls.logfile)

                #try:
                    #p2 = Process(target = cls.pushbullet, args = (title, message, pushbullet_api, debugx))
                    #p2.start()
                #except:
                    #try:
                        #cls.pushbullet(title, message, pushbullet_api, debugx)
                    #except:
                        #cls.logger(traceback.format_exc(growl = 0, syslog = 0), 'error')
                        #print("error send message to pushbullet ! [see log file !]")

                    #traceback.format_exc()
                if os.getenv('XNOTIFY_DEBUG') == '1': print("[XNOTIFY_DEBUG]", make_colors("pushbullet error", 'lw', 'r'))
            else:
                print(make_colors("pushbullet is active but no API !", 'b', 'y'))

        if os.getenv('XNOTIFY_DEBUG') == '1': print("[XNOTIFY_DEBUG]", "nmd:", (nmd and (cls.conf.get_config('service', 'nmd', '0') == '1' or cls.conf.get_config('service', 'nmd', '0') == 1)) or os.getenv('NMD') == '1')
        if (nmd and (cls.conf.get_config('service', 'nmd', '0') == '1' or cls.conf.get_config('service', 'nmd', '0') == 1)) or os.getenv('NMD') == '1':
            if os.getenv('XNOTIFY_DEBUG') == '1': print("[XNOTIFY_DEBUG]", "send to nmd ...")
            if nmd_api or cls.conf.get_config('nmd', 'api'):
                #cls.nmd(title, message, nmd_api, debugx = debugx)

                try:
                    p3 = Process(target = cls.nmd, args = (title, message, nmd_api, debugx))
                    p3.start()
                except:
                    try:
                        cls.nmd(title, message, nmd_api, debugx)
                    except:
                        cls.logger(traceback.format_exc(growl = 0, syslog = 0), cls.conf, 'error')
                        print("error send message to nmd ! [see log file !]")

                    traceback.format_exc()
                if os.getenv('XNOTIFY_DEBUG') == '1': print("[XNOTIFY_DEBUG]", make_colors("nmd error", 'lw', 'r'))

            else:
                print(make_colors("NMD is active but no API !", 'b', 'y'))
        debug(ntfy = ntfy)

        if os.getenv('XNOTIFY_DEBUG') == '1': print("[XNOTIFY_DEBUG]", "ntfy:", (ntfy and (cls.conf.get_config('service', 'ntfy', '0') == '1' or cls.conf.get_config('service', 'ntfy', '0') == 1)) or os.getenv('NTFY') == '1')
        if (ntfy and (cls.conf.get_config('service', 'ntfy', '0') == '1' or cls.conf.get_config('service', 'ntfy', '0') == 1)) or os.getenv('NTFY') == '1':
            if os.getenv('XNOTIFY_DEBUG') == '1': print("[XNOTIFY_DEBUG]", "send to ntfy ...")
            ntfy_icon = None
            if ntfy_icon or icon:
                try:
                    if 'http' == icon[:4]: ntfy_icon = icon
                except:
                    pass
                    #traceback.format_exc()

            debug(ntfy_servers = ntfy_servers)
            #cls.ntfy(app, title, message, ntfy_icon, server = ntfy_servers)

            try:
                p4 = Process(target = cls.ntfy, args = (app, title, message, cls.logfile, cls.ntfy_server, ntfy_icon, ntfy_servers))
                p4.start()
            except:
                try:
                    cls.ntfy(app, title, message, cls.logfile, cls.ntfy_server, ntfy_icon, ntfy_servers)
                except:
                    cls.logger(traceback.format_exc(growl = 0, syslog = 0), cls.conf, 'error')
                    print("error send message to ntfy ! [see log file !]")
                    ctraceback.CTraceback(*sys.exc_info())
                
            if os.getenv('XNOTIFY_DEBUG') == '1': print("[XNOTIFY_DEBUG]", make_colors("ntfy error", 'lw', 'r'))

        debug(syslog = syslog)
        if os.getenv('XNOTIFY_DEBUG') == '1': print("[XNOTIFY_DEBUG]", "syslog:", syslog)
        if syslog:
            if os.getenv('XNOTIFY_DEBUG') == '1': print("[XNOTIFY_DEBUG]", "send to syslog ...")
            syslog_server = syslog_server or ['127.0.0.1']
            for i in syslog_server:
                if ":" in i:
                    host, port = i.split(":")
                else:
                    host = '127.0.0.1'
                    port = 514
                debug(host = host)
                debug(port = port)
                tmessage = title + ": " + message
                #print("TMESSAGE:", tmessage)
                if SYSLOGX:
                    syslogx.syslog(tmessage, syslogx.LEVEL[(syslog_severity or 'info')], syslogx.FACILITY[(syslog_facility or 'daemon')], host.strip(), int(str(port).strip()))
        if os.getenv('DEBUG'):
            os.environ.pop('DEBUG')
        return True

    def test(cls):
        #def notify(self, title = "this is title", message = "this is message", app = None, event = None, host = None, port = None, timeout = None, icon = None, pushbullet_api = None, nmd_api = None, growl = True, pushbullet = True, nmd = True, debugx = True):
        cls.notify()

    def usage(cls):
        parser = argparse.ArgumentParser(formatter_class = argparse.RawTextHelpFormatter)
        # parser.add_argument('COMMAND', help = 'Command [serve]', nargs='?')
        parser.add_argument('-g', '--growl', action = 'store_true', help = 'Active Growl')
        parser.add_argument('-p', '--pushbullet', action = 'store_true', help = 'Active Pushbullet')
        parser.add_argument('-n', '--nmd', action = 'store_true', help = 'Active NotifyMyAndroid')
        parser.add_argument('-papi', '--pushbullet-api', action = 'store', help = 'Pushbullet API')
        parser.add_argument('-pnmd', '--nmd-api', action = 'store', help = 'NotifyMyAndroid API')
        parser.add_argument('-a', '--app', action = 'store', help = 'App Name for Growl')
        parser.add_argument('-e', '--event', action = 'store', help = 'Event Name for Growl')
        parser.add_argument('-i', '--icon', action = 'store', help = 'Icon Path for Growl')
        parser.add_argument('--growl-host', action = 'store', help = 'Host for Growl and Snarl', nargs = '*')
        parser.add_argument('--growl-port', action = 'store', help = 'Port for Growl and Snarl')
        parser.add_argument('-t', '--timeout', action = 'store', help = 'Timeout for Growl and Snarl')
        parser.add_argument('-x', '--priority', action = 'store', help = 'Priority for Growl and Snarl')
        parser.add_argument('TITLE', action = 'store', help = 'Title of Message', nargs='?')
        parser.add_argument('MESSAGE', action = 'store', help = 'Message', nargs='?')
        parser.add_argument('-s', '--server', action = 'store_true', help = 'start server')
        parser.add_argument('-r', '--server-as-router', action = 'store_true', help = 'start server as router')
        parser.add_argument('-H', '--server-host', action = 'store', help = 'Server/Router Bind/Listen On, default = 0.0.0.0', default = '0.0.0.0')
        parser.add_argument('-P', '--server-port', action = 'store', help = 'Server/Router bind/listen port, default = 33000', default = 33000, type = int)
        parser.add_argument('-c', '--client', action = 'store_true', help = 'start test client')

        parser.add_argument('--ntfy', action = 'store_true', help = 'Active ntfy')
        parser.add_argument('--ntfy-hosts', action = 'store', help = 'ntfy servers', nargs = '*')
        parser.add_argument('--ntfy-icon', action = 'store', help = 'ntfy icon, icon must url')
        parser.add_argument('--ntfy-priority', action = 'store', help = 'ntfy priority', type = int)
        parser.add_argument('--ntfy-tags', action = 'store', help = 'ntfy tags')
        parser.add_argument('--ntfy-click', action = 'store', help = 'ntfy click')
        parser.add_argument('--ntfy-attach', action = 'store', help = 'ntfy attach')
        parser.add_argument('--ntfy-email', action = 'store', help = 'ntfy email')
        parser.add_argument('--ntfy-filename', action = 'store', help = 'ntfy filename')

        parser.add_argument('--no-growl', help = 'Disable send to growl', action = 'store_false')
        parser.add_argument('--no-pushbullet', help = 'Disable send to pushbullet', action = 'store_false')
        parser.add_argument('--no-nmd', help = 'Disable send to nmd', action = 'store_false')
        parser.add_argument('--no-ntfy', help = 'Disable send to ntfy', action = 'store_false')
        parser.add_argument('--no-syslog', help = 'Disable send to syslog', action = 'store_false')

        parser.add_argument('--sticky', help = 'Set growl sticky: message no disappear', action = 'store_true')
        parser.add_argument('-d', '--debug', help = 'Show debugging', action = 'store_true')
        parser.add_argument('--callback', help = 'GNTP Callback growl', action = 'store')
        parser.add_argument('--syslog-server', help = 'Custom syslog servers, default is "localhost" and from config file', action = 'store', nargs = '*')
        parser.add_argument('--syslog-severity', help = 'Syslog severity, default is "info" and from config file', action = 'store', default = "info")
        parser.add_argument('--syslog-facility', help = 'Syslog facility, default is "daemon" and from config file', action = 'store', default = "daemon")
        parser.add_argument('-so', '--to-server-only', help = 'disable/off growl, pushbullet, nmd, ntfy but enable send to server/router', action = 'store_true')


        if len(sys.argv) == 1:
            parser.print_help()
        else:
            if '-s' in sys.argv[1:] or '--server' in sys.argv[1:]:
                server()
            elif '-r' in sys.argv[1:] or '--server-as-router' in sys.argv[1:]:
                server(as_router = True)
            else:
                args = parser.parse_args()

                cls.syslog = args.no_syslog
                cls.active_growl = args.no_growl
                cls.active_nmd = args.no_nmd
                cls.active_pushbullet = args.no_pushbullet
                cls.active_ntfy = args.no_ntfy

                if args.server:
                    server()
                else:
                    if args.to_server_only:
                        cls.syslog = False
                        cls.active_growl = False
                        cls.active_nmd = False
                        cls.active_pushbullet = False
                        cls.active_ntfy = False

                    gntp_callback = None
                    if args.callback:
                        gntp_callback = eval(args.callback)

                    if args.TITLE and args.MESSAGE:
                        if args.growl and not args.to_server_only:
                            #cls.growl(args.TITLE, args.app, args.event, args.MESSAGE, args.growl_host, args.growl_port, args.timeout, args.icon)
                            cls.growl(args.app, args.event, args.TITLE, args.MESSAGE, args.event, args.growl_host, args.timeout, args.icon, sticky = args.sticky)
                        elif args.pushbullet and not args.to_server_only:
                            cls.pushbullet(args.TITLE, args.MESSAGE, False, cls.pushbullet_api, cls.active_pushbullet, cls.title, cls.message, cls.logfile)
                        elif args.nmd and not args.to_server_only:
                            cls.nmd(args.TITLE, args.MESSAGE, args.nmd_api)
                        elif args.ntfy and not args.to_server_only:
                            cls.ntfy(args.app, args.TITLE, args.MESSAGE, cls.logfile, cls.ntfy_server, args.ntfy_icon, args.ntfy_priority, args.ntfy_tags, args.ntfy_click, args.ntfy_attach, None, args.ntfy_email, args.ntfy_filename, server=args.ntfy_hosts)
                        else:
                            debug(args_ntfy_hosts = args.ntfy_hosts)
                            server_host = args.server_host
                            if server_host == '0.0.0.0':
                                server_host = '127.0.0.1'                    
                            if args.server or args.server_as_router:
                                server(args.server_host, args.server_port, args.server_as_router)

                            elif args.client:
                                client(args.TITLE, args.MESSAGE, server_host, args.server_port)
                            else:
                                debug(args_app = args.app, debug = 1)
                                debug(args_event = args.event, debug = 1)
                                debug(args_TITLE = args.TITLE, debug = 1)
                                debug(args_MESSAGE = args.MESSAGE, debug = 1)
                                
                                cls.send(args.app, args.event, args.TITLE, args.MESSAGE, args.event, args.growl_host, args.growl_port, args.timeout, args.icon, args.pushbullet_api, args.nmd_api, args.no_growl, args.no_pushbullet, args.no_nmd, args.no_ntfy, args.debug, gntp_callback, gntp_callback, args.ntfy_hosts, args.sticky, args.priority, args.ntfy_icon, args.no_syslog, args.syslog_server, server_host, args.server_port, args.to_server_only, None, args.syslog_severity)

def usage():
    c = notify('xnotify')
    c.usage()

if __name__ == '__main__':
    #notify.ntfy('battmon', 'test from python', "FULL", "https://www.clipartmax.com/png/small/457-4573861_512-x-512-1-battery-full-icon-png.png")
    #notify.ntfy('battmon', 'test from python', "FULL", "c:\PROJECTS\battmon\icon.png")
    usage()
    #c.server()
    #c.test_client()
    
    #from mpd import MPDClient
    #c = MPDClient()
    #c.connect('127.0.0.1', 6600)
    #song = c.currentsong()
    
    #n = notify('MPD-Ticker', ['New Song'])
    #n.send(title = 'MPD Ticker - New Song', message = f"{song.get('title')}\n{song.get('album')}\n{song.get('artist')}\n", icon = 'growl.png')

# by LICFACE <licface@yahoo.com>

