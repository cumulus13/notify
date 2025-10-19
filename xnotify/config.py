from configset import configset
import os

def xconf():
    configname = os.path.join(os.path.dirname(__file__), 'notify.ini')
    config = configset(configname)
    return config

def show_config(conf):
    all_config = conf.read_all_config()
    return all_config

def get_config(conf, *args, **kwargs):
    return conf.get_config(*args, **kwargs)

def read_config(conf, *args, **kwargs):
    return conf.read_config(*args, **kwargs)

def write_config(conf, *args, **kwargs):
    return conf.write_config(*args, **kwargs)

conf = xconf()