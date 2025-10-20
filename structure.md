xnotify/
├── __init__.py                 # Main package (backward compatible)
├── cli.py                      # CLI interface
├── setup.py                    # Package setup
├── README.md                   # Documentation
├── MIGRATION_GUIDE.md         # Migration guide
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
│
└── utils/
    ├── __init__.py
    └── icons.py               # IconManager