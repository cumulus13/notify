"""
xnotify usage examples
"""

# ============================================================
# Example 1: Simple Notification
# ============================================================
from xnotify import notify

# Create notifier
n = notify('MyApp')

# Send notification
n.send('Hello', 'This is a test notification')


# ============================================================
# Example 2: Specific Notifiers
# ============================================================
from xnotify import notify

# Enable specific notifiers
n = notify('MyApp', growl=True, ntfy=True)

# Send via enabled notifiers
n.send('Title', 'Message')


# ============================================================
# Example 3: Direct Notifier Methods
# ============================================================
from xnotify import notify

# Growl
notify.growl('MyApp', 'Info', 'Title', 'Message',
            host=['192.168.1.100'],
            sticky=True,
            priority=1)

# Pushbullet
notify.pushbullet('Title', 'Message',
                 api='your_api_key')

# Ntfy
notify.ntfy('my-topic', 'Title', 'Message',
           servers=['https://ntfy.sh/'],
           priority=3,
           tags=['warning'])


# ============================================================
# Example 4: Using NotificationManager
# ============================================================
from xnotify import NotificationManager

# Create manager
manager = NotificationManager()

# Configure notifiers
manager.enable_notifier('growl')
manager.enable_notifier('ntfy')
manager.disable_notifier('pushbullet')

# Send notification
results = manager.send('Title', 'Message',
                      app='MyApp',
                      icon='/path/to/icon.png')

# Check results
for notifier, success in results.items():
    if success:
        print(f"✓ {notifier}")
    else:
        print(f"✗ {notifier}")


# ============================================================
# Example 5: Custom Configuration
# ============================================================
from xnotify import ConfigManager, NotificationManager

# Load custom config
config = ConfigManager('my_config.ini')

# Create manager with config
manager = NotificationManager(config)

# Send notification
manager.send('Title', 'Message')


# ============================================================
# Example 6: Server Mode
# ============================================================
from xnotify import notify

# Start server (blocking)
notify.server(host='0.0.0.0', port=33000, as_router=True)


# ============================================================
# Example 7: Client Mode
# ============================================================
from xnotify import NotificationClient

# Create client
client = NotificationClient('192.168.1.100', 33000)

# Send notification
client.send('Title', 'Message from client')

# Close client
client.close()

# Or use context manager
with NotificationClient('192.168.1.100', 33000) as client:
    client.send('Title', 'Message')


# ============================================================
# Example 8: Individual Notifiers
# ============================================================
from xnotify import GrowlNotifier, PushbulletNotifier, NtfyNotifier
from xnotify import ConfigManager, Logger

# Setup
config = ConfigManager()
logger = Logger()

# Create notifiers
growl = GrowlNotifier(config, logger)
pushbullet = PushbulletNotifier(config, logger)
ntfy = NtfyNotifier(config, logger)

# Enable/disable
growl.enable()
pushbullet.disable()

# Send via specific notifier
growl.send('Title', 'Message',
          app='MyApp',
          event='Info',
          sticky=True)

ntfy.send('Title', 'Message',
         app='my-topic',
         priority=3,
         tags=['alert', 'important'])


# ============================================================
# Example 9: Error Handling
# ============================================================
from xnotify import NotificationManager

manager = NotificationManager()

try:
    results = manager.send('Title', 'Message')
    
    # Check which notifiers succeeded
    success_count = sum(1 for v in results.values() if v)
    total_count = len(results)
    
    print(f"Sent successfully to {success_count}/{total_count} notifiers")
    
    # Handle individual failures
    for notifier, success in results.items():
        if not success:
            print(f"Failed to send via {notifier}")
            
except Exception as e:
    print(f"Error sending notification: {e}")


# ============================================================
# Example 10: Advanced Ntfy Usage
# ============================================================
from xnotify import NtfyNotifier
from xnotify import ConfigManager, Logger

config = ConfigManager()
logger = Logger()
ntfy = NtfyNotifier(config, logger)
ntfy.enable()

# Send with actions
actions = [
    {
        'action': 'view',
        'label': 'Open Portal',
        'url': 'https://example.com'
    },
    {
        'action': 'http',
        'label': 'Turn On',
        'url': 'https://api.example.com/turn-on',
        'method': 'POST'
    }
]

ntfy.send_with_actions(
    'Server Alert',
    'Your server needs attention',
    actions=actions,
    app='server-alerts',
    priority=4,
    tags=['warning', 'server']
)

# Send with attachment
ntfy.send_with_attachment(
    'Report Ready',
    'Your monthly report is ready',
    attachment_url='https://example.com/report.pdf',
    filename='monthly-report.pdf',
    app='reports'
)


# ============================================================
# Example 11: Multiple Growl Hosts
# ============================================================
from xnotify import GrowlNotifier
from xnotify import ConfigManager, Logger

config = ConfigManager()
logger = Logger()
growl = GrowlNotifier(config, logger)
growl.enable()

# Send to multiple Growl servers
growl.send(
    'Title',
    'Message sent to multiple hosts',
    app='MyApp',
    event='Info',
    host=['192.168.1.100:23053', '192.168.1.101:23053'],
    sticky=False,
    priority=0
)


# ============================================================
# Example 12: Logging
# ============================================================
from xnotify import Logger

# Create logger
logger = Logger(log_file='/var/log/xnotify.log')

# Log different levels
logger.debug('Debug message')
logger.info('Info message')
logger.warning('Warning message')
logger.error('Error message')
logger.critical('Critical message')

# Generic log
logger.log('Custom message', level='CUSTOM')


# ============================================================
# Example 13: Pushbullet Devices
# ============================================================
from xnotify import PushbulletNotifier
from xnotify import ConfigManager, Logger

config = ConfigManager()
logger = Logger()
pb = PushbulletNotifier(config, logger)
pb.enable()

# Get available devices
devices = pb.get_devices()
for device in devices:
    print(f"Device: {device.nickname}")

# Send to specific device
if devices:
    pb.send('Title', 'Message', device=devices[0])

# Get channels
channels = pb.get_channels()
for channel in channels:
    print(f"Channel: {channel.name}")


# ============================================================
# Example 14: Syslog Severity and Facility
# ============================================================
from xnotify import SyslogNotifier
from xnotify import ConfigManager, Logger

config = ConfigManager()
logger = Logger()
syslog = SyslogNotifier(config, logger)
syslog.enable()

# Send with different severity levels
syslog.send('Emergency', 'System is unusable',
           severity='emergency',
           facility='kern')

syslog.send('Alert', 'Action must be taken',
           severity='alert',
           facility='daemon')

syslog.send('Info', 'Informational message',
           severity='info',
           facility='local0')

# Send to multiple syslog servers
syslog.send('Title', 'Message',
           servers=['192.168.1.100:514', '192.168.1.101:514'],
           severity='warning',
           facility='daemon')


# ============================================================
# Example 15: Configuration Management
# ============================================================
from xnotify import ConfigManager

# Load config
config = ConfigManager('notify.ini')

# Get values
growl_enabled = config.get('service', 'growl', '1')
pushbullet_api = config.get('pushbullet', 'api', None)

# Set values
config.set('service', 'ntfy', '1')
config.set('ntfy', 'server', 'https://ntfy.sh/')

# Get all config
all_config = config.get_all()
for section, values in all_config.items():
    print(f"[{section}]")
    for key, value in values.items():
        print(f"  {key} = {value}")

# Reload config
config.reload()


# ============================================================
# Example 16: Backward Compatibility
# ============================================================
# Old style usage still works
from xnotify import notify

# Old class method style
# notify().send('MyApp', 'Info', 'Title', 'Message',
notify().send('Title', 'Message', notifiers=["growl", 'pushbullet', 'nmd'])
           # growl=True,
           # pushbullet=False,
           # nmd=False, )

# Register Growl application
# notify().register('MyApp', ['Info', 'Warning', 'Error'], '/path/to/icon.png')
notify.register('MyApp', ['Info', 'Warning', 'Error'])


# ============================================================
# Example 17: Full Example - Monitoring Script
# ============================================================
from xnotify import NotificationManager, ConfigManager
import time
import psutil

# Setup
config = ConfigManager()
manager = NotificationManager(config)

# Enable notifiers
manager.enable_notifier('growl')
manager.enable_notifier('ntfy')
manager.enable_notifier('syslog')

def check_system():
    """Check system resources"""
    cpu = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent
    
    return cpu, memory, disk

def send_alert(title, message, severity='warning'):
    """Send alert through multiple channels"""
    results = manager.send(
        title,
        message,
        app='SystemMonitor',
        event=severity.capitalize(),
        priority=2 if severity == 'warning' else 4,
        tags=[severity, 'system'],
        severity=severity,
        facility='daemon'
    )
    
    return results

# Monitor loop
print("Starting system monitoring...")
while True:
    try:
        cpu, memory, disk = check_system()
        
        # Check thresholds
        if cpu > 90:
            send_alert('High CPU Usage',
                      f'CPU usage is at {cpu}%',
                      severity='critical')
        
        if memory > 85:
            send_alert('High Memory Usage',
                      f'Memory usage is at {memory}%',
                      severity='warning')
        
        if disk > 90:
            send_alert('Low Disk Space',
                      f'Disk usage is at {disk}%',
                      severity='critical')
        
        # Wait before next check
        time.sleep(60)
        
    except KeyboardInterrupt:
        print("\nStopping monitoring...")
        break
    except Exception as e:
        print(f"Error: {e}")
        time.sleep(60)


# ============================================================
# Example 18: Web Application Integration (Flask)
# ============================================================
from flask import Flask, request, jsonify
from xnotify import NotificationManager

app = Flask(__name__)
manager = NotificationManager()

@app.route('/notify', methods=['POST'])
def notify_endpoint():
    """API endpoint to send notifications"""
    data = request.get_json()
    
    title = data.get('title', 'Notification')
    message = data.get('message', '')
    notifiers = data.get('notifiers', None)
    
    if not message:
        return jsonify({'error': 'Message is required'}), 400
    
    # Send notification
    results = manager.send(title, message, notifiers=notifiers)
    
    # Return results
    return jsonify({
        'success': all(results.values()),
        'results': results
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)


# ============================================================
# Example 19: Command Line Tool Integration
# ============================================================
#!/usr/bin/env python
"""
Custom notification wrapper
"""
import sys
from xnotify import notify

def main():
    if len(sys.argv) < 3:
        print("Usage: notify-me <title> <message>")
        sys.exit(1)
    
    title = sys.argv[1]
    message = sys.argv[2]
    
    # Send notification
    n = notify('NotifyMe', growl=True, ntfy=True)
    n.send(title, message)
    
    print(f"Notification sent: {title}")

if __name__ == '__main__':
    main()


# ============================================================
# Example 20: Testing Notifiers
# ============================================================
from xnotify import NotificationManager

def test_notifiers():
    """Test all configured notifiers"""
    manager = NotificationManager()
    
    notifiers = ['growl', 'pushbullet', 'nmd', 'ntfy', 'syslog']
    
    print("Testing notifiers...")
    print("-" * 50)
    
    for notifier_name in notifiers:
        notifier = manager.notifiers[notifier_name]
        
        print(f"\nTesting {notifier_name}...")
        print(f"  Active: {notifier.is_active()}")
        print(f"  Valid Config: {notifier.validate_config()}")
        
        if notifier.is_active() and notifier.validate_config():
            result = notifier.send(
                f'{notifier_name.upper()} Test',
                f'This is a test notification from {notifier_name}'
            )
            print(f"  Result: {'✓ Success' if result else '✗ Failed'}")
        else:
            print(f"  Skipped (not active or invalid config)")
    
    print("-" * 50)
    print("Testing complete!")

if __name__ == '__main__':
    test_notifiers()