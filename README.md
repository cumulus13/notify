# xnotify

Cross-platform notification system supporting multiple notification services.

## Features

- **Multiple Notification Services**
  - Growl/GNTP (Mac, Windows, Linux)
  - Pushbullet
  - NotifyMyDevice (NMD)
  - Ntfy
  - Syslog

- **Server/Client Architecture**
  - UDP notification server
  - Client mode for remote notifications
  - Server can act as router to forward notifications

- **Flexible Configuration**
  - INI configuration file
  - Environment variables
  - Command-line arguments

- **Easy to Use**
  - Simple Python API
  - Command-line interface
  - Backward compatible with old xnotify

## Installation

```bash
# Basic installation
pip install xnotify

# With optional dependencies
pip install xnotify[all]

# Or individual services
pip install xnotify[pushbullet]
pip install xnotify[syslog]
```

## Quick Start

### Command Line

```bash
# Send simple notification
xnotify "My Title" "My Message"

# Enable specific notifiers
xnotify -g --pushbullet "Title" "Message"

# Start server
xnotify -s -H 0.0.0.0 -P 33000

# Start server as router (forwards to notifiers)
xnotify -r -H 0.0.0.0 -P 33000

# Send to server
xnotify -c -H 192.168.1.100 "Title" "Message"
```

### Python API

```python
from xnotify import notify

# Simple notification
n = notify('MyApp')
n.send('Title', 'Message')

# Enable specific notifiers
n = notify('MyApp', growl=True, pushbullet=True)
n.send('Title', 'Message')

# Direct notifier methods
notify.growl('MyApp', 'Event', 'Title', 'Message')
notify.pushbullet('Title', 'Message', api='your_api_key')
notify.ntfy('topic', 'Title', 'Message')
```

### Advanced Usage

```python
from xnotify import NotificationManager

# Create manager
manager = NotificationManager()

# Enable/disable specific notifiers
manager.enable_notifier('growl')
manager.disable_notifier('pushbullet')

# Send notification
results = manager.send(
    'My Title',
    'My Message',
    notifiers=['growl', 'ntfy'],
    app='MyApp',
    icon='/path/to/icon.png'
)

# Check results
for notifier, success in results.items():
    print(f"{notifier}: {'✓' if success else '✗'}")
```

## Configuration

### Configuration File

Create `notify.ini`:

```ini
[service]
growl = 1
pushbullet = 0
nmd = 0
ntfy = 1
syslog = 1

[growl]
host = 127.0.0.1,192.168.1.100:23053
port = 23053
timeout = 20
sticky = 0
priority = 0

[pushbullet]
api = your_api_key_here

[nmd]
api = your_api_key_here

[ntfy]
server = https://ntfy.sh/
icon = https://example.com/icon.png

[syslog]
server = 127.0.0.1:514
severity = info
facility = daemon

[LOG]
max_size = 10MB

[sound]
active = 1
file = /path/to/sound.wav
```

### Environment Variables

```bash
export GROWL=1
export PUSHBULLET=1
export PUSHBULLET_API=your_api_key
export NMD=1
export NMD_API=your_api_key
export NTFY=1
```

## Notifier-Specific Options

### Growl

```python
notify.growl(
    app='MyApp',
    event='MyEvent',
    title='Title',
    message='Message',
    host=['192.168.1.100:23053'],
    sticky=True,
    priority=1,
    icon='/path/to/icon.png'
)
```

### Pushbullet

```python
notify.pushbullet(
    title='Title',
    message='Message',
    api='your_api_key',
    device='device_iden',  # optional
    channel='channel_tag'  # optional
)
```

### Ntfy

```python
notify.ntfy(
    app='topic_name',
    title='Title',
    message='Message',
    servers=['https://ntfy.sh/'],
    icon='https://example.com/icon.png',
    priority=3,
    tags=['warning', 'alert'],
    click='https://example.com',
    attach='https://example.com/file.pdf',
    filename='document.pdf'
)
```

### Syslog

```python
notify.syslog(
    title='Title',
    message='Message',
    servers=['192.168.1.100:514'],
    severity='warning',
    facility='daemon'
)
```

## Server/Client Mode

### Start Server

```bash
# Basic server
xnotify --server

# Server as router (forwards to configured notifiers)
xnotify --server-as-router -H 0.0.0.0 -P 33000
```

### Send via Client

```bash
# Command line
xnotify -c -H 192.168.1.100 -P 33000 "Title" "Message"

# Python
from xnotify import NotificationClient

client = NotificationClient('192.168.1.100', 33000)
client.send('Title', 'Message')
client.close()
```

## Architecture

```
xnotify/
├── __init__.py                 # Main package (backward compatible)
├── cli.py                      # CLI interface
├── examples.py                 # Usage examples
├── notify.ini                  # Configuration file
│
├── core/
│   ├── __init__.py
│   ├── base.py                # NotificationManager & BaseNotifier
│   ├── config.py              # ConfigManager
│   └── logger.py              # Logger
│
├── notifiers/
│   ├── __init__.py
│   ├── growl.py               # GrowlNotifier
│   ├── pushbullet.py          # PushbulletNotifier
│   ├── nmd.py                 # NMDNotifier
│   ├── ntfy.py                # NtfyNotifier
│   └── syslog.py              # SyslogNotifier
│
├── server/
│   ├── __init__.py
│   ├── server.py              # NotificationServer
│   └── client.py              # NotificationClient
│__ sounds/
│   |__ default.wav
│
└── utils/
    ├── __init__.py
    └── icons.py               # IconManager
```

## Requirements

- Python 2.7 or Python 3.6+
- configset
- make-colors
- gntplib
- bitmath
- requests

Optional:
- pushbullet.py (for Pushbullet support)
- syslogx (for Syslog support)

## License

MIT License

## Author
[Hadi Cahyadi](mailto:cumulus13@gmail.com)
    

[![Buy Me a Coffee](https://www.buymeacoffee.com/assets/img/custom_images/orange_img.png)](https://www.buymeacoffee.com/cumulus13)

[![Donate via Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/cumulus13)
 
[Support me on Patreon](https://www.patreon.com/cumulus13)

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Changelog

### 2.0.0
- Complete rewrite with modular architecture
- Separated notifiers into individual modules
- Improved error handling and logging
- Better configuration management
- Enhanced CLI interface
- Added comprehensive documentation

### 1.x
- Original monolithic implementation

