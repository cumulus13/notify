"""
Setup script for xnotify
"""
from setuptools import setup, find_packages
import os

# Read README
def read_file(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        return f.read()

# Get version
def get_version1():
    with open('xnotify/__init__.py', 'r') as f:
        for line in f:
            if line.startswith('__version__'):
                return line.split('=')[1].strip().strip('"').strip("'")
    return '0.0.0'

def get_version() -> str:
    """Get version from __version__.py file"""
    from pathlib import Path
    try:
        version_file = Path(__file__).parent / "__version__.py"
        if version_file.is_file():
            with open(version_file, "r") as f:
                for line in f:
                    if line.strip().startswith("version"):
                        parts = line.split("=")
                        if len(parts) == 2:
                            return parts[1].strip().strip('"').strip("'")
    except:
        pass
    return "2.0"

VERSION = get_version1() if not get_version1() == "0.0.0" else get_version()

setup(
    name='xnotify',
    version=VERSION,
    description='Cross-platform notification system',
    long_description=read_file('README.md') if os.path.exists('README.md') else '',
    long_description_content_type='text/markdown',
    author='Hadi Cahyadi',
    author_email='cumulus13@gmail.com',
    url='https://github.com/cumulus13/xnotify',
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        'configset',
        'make-colors',
        'gntplib',
        'bitmath',
        'requests',
    ],
    extras_require={
        'pushbullet': ['pushbullet.py'],
        'syslog': ['syslogx'],
        'all': ['pushbullet.py', 'syslogx'],
    },
    entry_points={
        'console_scripts': [
            'xnotify=xnotify.cli:main',
            'notify=xnotify.cli:main',
        ],
    },
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 2',
        'Programming Language :: Python :: 2.7',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.6',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Operating System :: OS Independent',
        'Topic :: Software Development :: Libraries :: Python Modules',
        'Topic :: System :: Monitoring',
        'Topic :: Communications',
    ],
    python_requires='>=2.7, !=3.0.*, !=3.1.*, !=3.2.*, !=3.3.*, !=3.4.*, !=3.5.*',
    keywords='notification growl pushbullet ntfy syslog',
    project_urls={
        'Bug Reports': 'https://github.com/cumulus13/xnotify/issues',
        'Source': 'https://github.com/cumulus13/xnotify',
    },
)