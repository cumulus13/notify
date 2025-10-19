import sys
from ctraceback import CTraceback
sys.excepthook = CTraceback
import os
import mimetypes

def makeicon(path=None, stricon = None): # return str file path
    if os.getenv('DEBUG_EXTRA'): print("path:", path)
    if stricon:
        if os.path.isfile(stricon):
            if not "image" in mimetypes.guess_type(path)[0]:
                stricon = None
        elif not len(stricon) > 200:
            stricon = None
    if not path and not stricon:
        imgfile = os.path.realpath(os.path.join(os.path.dirname(__file__), 'growl.png'))
        if os.getenv('DEBUG_EXTRA'): print("imgfile:", imgfile)
        if os.path.isfile(imgfile):
            return imgfile
    else:
        if os.path.isdir(path):
            imgfile = os.path.join(path, 'growl.png')
        elif os.path.isfile(path):
            if "image" in mimetypes.guess_type(path)[0]:
                return os.path.realpath(path)
        #else:
            #if path:
                #imgfile = os.path.join(path, 'growl.png')
            #else:
                #imgfile = os.path.abspath(os.path.join(os.path.dirname(__file__), 'growl.png'))
            #if os.path.isfile(imgfile):
                #if "image" in mimetypes.guess_type(imgfile)[0]:
                    #return imgfile
                
    
    stricon = stricon or open(os.path.join(os.path.dirname(os.path.realpath(__file__)), 'icon.txt'), 'r').read()

    if os.getenv('DEBUG_EXTRA'):
        print("make_icon -> imgfile =", imgfile)
        print("make_icon -> type(stricon) =", type(stricon))
        print("make_icon -> len(stricon) =", len(stricon))

    if sys.version_info.major == 2:
        with open(imgfile, 'wb') as img:
            img.write(stricon.decode('base64'))
    else:
        try:
            with open(imgfile, 'wb') as img:
                import base64
                img.write(base64.b64decode(stricon))
        except TypeError:
            with open(imgfile, 'w') as img:
                import base64
                img.write(base64.b64decode(stricon))            
                
    if os.getenv('DEBUG_EXTRA'): print("make_icon -> imgfile =", imgfile)
    
    return imgfile
