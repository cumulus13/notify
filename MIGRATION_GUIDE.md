# Migration Guide: xnotify v1.x to v2.0

This guide helps you migrate from the old monolithic xnotify to the new modular version.

## What's Changed

### Architecture
- ✅ Modular structure (separate files for each notifier)
- ✅ Improved error handling
- ✅ Better logging system
- ✅ Enhanced configuration management
- ✅ Type hints and better documentation

### API
- ✅ Backward compatible with v1.x
- ✅ New `NotificationManager` class
- ✅ Individual notifier classes
- ✅ Improved CLI interface

## Quick Migration

### Basic Usage (No Changes Needed)

```python
# Old code (still works)
from xnotify import notify

n = notify('MyApp')
n.send('Title', 'Message')
```

### Class Methods (No Changes Needed)

```python
# Old code (still works)
from xnotify import notify

notify.growl('MyApp', 'Event', 'Title', 'Message')
notify.pushbullet('Title', 'Message', api='key')
```

### Server Mode (No Changes Needed)

```bash
# Old command (still works)
python -m xnotify -s

# Or
xnotify --server
```

## New Features You Should Use

### 1. NotificationManager

**Old Way:**
```python
from xnotify import notify

n = notify('MyApp')
n.send('Title', 'Message', growl=True, pushbullet=True)
```

**New Way (Recommended):**
```python
from xnotify import NotificationManager

manager = NotificationManager()
manager.enable_notifier('growl')
manager.enable_notifier('pushbullet')

results = manager.send('Title', 'Message')
```

**Benefits:**
- Better control over notifiers
- Detailed results per notifier
- Easier error handling

### 2. Individual Notifier Classes

**Old Way:**
```python
# Everything in one class
from xnotify import notify
notify.growl('MyApp', 'Event', 'Title', 'Message')
```

**New Way:**
```python
# Direct access to notifier
from xnotify import GrowlNotifier, ConfigManager, Logger

config = ConfigManager()
logger = Logger()
growl = GrowlNotifier(config, logger)

growl.send('Title', 'Message', app='MyApp', event='Info')
```

**Benefits:**
- More control over individual notifiers
- Better testing
- Easier customization

### 3. Configuration Management

**Old Way:**
```python
from xnotify import notify
# Config hardcoded or from notify.ini
```

**New Way:**
```python
from xnotify import ConfigManager

# Load custom config
config = ConfigManager('my_config.ini')

# Get/set values programmatically
config.set('service', 'growl', '1')
api_key = config.get('pushbullet', 'api')
```

**Benefits:**
- Multiple config file support
- Programmatic config management
- Better validation

### 4. Improved Logging

**Old Way:**
```python
# Logging was internal
```

**New Way:**
```python
from xnotify import Logger

logger = Logger('/var/log/xnotify.log')
logger.info('Notification sent')
logger.error('Failed to send')
```

**Benefits:**
- Custom log files
- Different log levels
- Log rotation support

## Step-by-Step Migration

### Step 1: Update Installation

```bash
# Uninstall old version
pip uninstall xnotify

# Install new version
pip install xnotify

# Or with extras
pip install xnotify[all]
```

### Step 2: Test Existing Code

Your existing code should still work:

```python
from xnotify import notify

# This still works
n = notify('MyApp')
n.send('Title', 'Message')
```

### Step 3: Gradually Adopt New API

Start using new features one at a time:

```python
# Step 1: Use NotificationManager
from xnotify import NotificationManager

manager = NotificationManager()
manager.send('Title', 'Message')

# Step 2: Enable specific notifiers
manager.enable_notifier('growl')
manager.disable_notifier('pushbullet')

# Step 3: Handle results
results = manager.send('Title', 'Message')
for notifier, success in results.items():
    if not success:
        print(f"Failed: {notifier}")
```

### Step 4: Update Configuration

Old `notify.ini`:
```ini
[growl]
host = 127.0.0.1
```

New `notify.ini` (more options):
```ini
[service]
growl = 1
pushbullet = 0
ntfy = 1

[growl]
host = 127.0.0.1,192.168.1.100:23053
port = 23053
timeout = 20
sticky = 0

[ntfy]
server = https://ntfy.sh/
icon = https://example.com/icon.png

[LOG]
max_size = 10MB
```

## Breaking Changes

### 1. Import Changes

**Old:**
```python
from notify import notify  # Might not work
```

**New:**
```python
from xnotify import notify  # Always use xnotify
```

### 2. Internal Methods

Some internal methods have been refactored:

**Old:**
```python
notify._some_internal_method()  # Don't use internal methods
```

**New:**
```python
# Use public API instead
from xnotify import NotificationManager
manager = NotificationManager()
```

### 3. Configuration Path

**Old:**
- Only looked in current directory

**New:**
- Searches multiple locations:
  1. Current directory
  2. Package directory
  3. ~/.config/xnotify/
  4. /etc/xnotify/

## Common Migration Scenarios

### Scenario 1: Simple Script

**Before:**
```python
#!/usr/bin/env python
from xnotify import notify

n = notify('MyScript')
n.send('Done', 'Script completed')
```

**After (No changes needed):**
```python
#!/usr/bin/env python
from xnotify import notify

n = notify('MyScript')
n.send('Done', 'Script completed')
```

### Scenario 2: Multiple Notifiers

**Before:**
```python
from xnotify import notify

n = notify('MyApp')
n.send('Title', 'Message',
       growl=True,
       pushbullet=True,
       ntfy=True)
```

**After (Recommended):**
```python
from xnotify import NotificationManager

manager = NotificationManager()
manager.enable_notifier('growl')
manager.enable_notifier('pushbullet')
manager.enable_notifier('ntfy')

results = manager.send('Title', 'Message')
```

### Scenario 3: Server/Client

**Before:**
```python
# Server
from xnotify import notify
notify.server(host='0.0.0.0', port=33000)

# Client
notify.client('Title', 'Message', '192.168.1.100', 33000)
```

**After (No changes or use new classes):**
```python
# Option 1: No changes (still works)
from xnotify import notify
notify.server(host='0.0.0.0', port=33000)

# Option 2: Use new classes
from xnotify import NotificationServer, NotificationClient

# Server
server = NotificationServer('0.0.0.0', 33000, as_router=True)
server.start()

# Client
client = NotificationClient('192.168.1.100', 33000)
client.send('Title', 'Message')
client.close()
```

## Testing Your Migration

### Test Script

```python
#!/usr/bin/env python
"""Test xnotify migration"""

from xnotify import notify, NotificationManager

def test_old_api():
    """Test old API compatibility"""
    print("Testing old API...")
    n = notify('TestApp')
    n.send('Old API Test', 'This uses the old API')
    print("✓ Old API works")

def test_new_api():
    """Test new API"""
    print("\nTesting new API...")
    manager = NotificationManager()
    results = manager.send('New API Test', 'This uses the new API')
    
    success_count = sum(1 for v in results.values() if v)
    print(f"✓ New API works ({success_count} notifiers)")

if __name__ == '__main__':
    test_old_api()
    test_new_api()
    print("\n✓ All tests passed!")
```

## Getting Help

If you encounter issues during migration:

1. Check the [README.md](README.md) for examples
2. Look at [examples.py](examples.py) for usage patterns
3. Open an issue on GitHub
4. Check the documentation

## Rollback Plan

If you need to rollback:

```bash
# Uninstall v2
pip uninstall xnotify

# Install v1 (if available)
pip install xnotify==1.x.x
```

## Summary

- ✅ Most code works without changes
- ✅ New API provides better control
- ✅ Modular structure easier to maintain
- ✅ Backward compatibility maintained
- ✅ Gradual migration recommended

Start using new features gradually while keeping existing code working.