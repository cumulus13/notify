#!/usr/bin/env python

import os
import sys
from pydebugger.debug import debug
import bitmath
import traceback
from datetime import datetime

def logger(message, config, status="info", logfile = None):
    #logfile = os.path.join(os.path.dirname(os.path.realpath(__file__)), os.path.basename(self.conf.configname).split(".")[0] + ".log")
    logfile = logfile or os.path.join(os.path.dirname(os.path.realpath(__file__)), "notify.log")
    if not os.path.isfile(logfile):
        lf = open(logfile, 'wb')
        lf.close()
    real_size = bitmath.getsize(logfile).kB.value
    max_size = config.get_config("LOG", 'max_size')
    debug(max_size = max_size)
    if max_size:
        debug(is_max_size = True)
        try:
            max_size = bitmath.parse_string_unsafe(max_size).kB.value
        except:
            max_size = 0
        if real_size > max_size:
            try:
                os.remove(logfile)
            except:
                print("ERROR: [remove logfile]:", traceback.format_exc())
            try:
                lf = open(logfile, 'wb')
                lf.close()
            except:
                print("ERROR: [renew logfile]:", traceback.format_exc())


    str_format = datetime.strftime(datetime.now(), "%Y/%m/%d %H:%M:%S.%f") + " - [{}] {}".format(status, message) + "\n"
    with open(logfile, 'ab') as ff:
        if sys.version_info.major == 3:
            ff.write(bytes(str_format, encoding='utf-8'))
        else:
            ff.write(str_format)
