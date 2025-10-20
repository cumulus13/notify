"""
Command-line interface for xnotify
"""
import sys
import argparse
from .core.base import NotificationManager
from .core.config import ConfigManager
from .server.server import NotificationServer
from .server.client import NotificationClient


class CLI:
    """Command-line interface handler"""
    
    def __init__(self):
        self.parser = self._create_parser()
        
    def _create_parser(self):
        """Create argument parser"""
        parser = argparse.ArgumentParser(
            description='xnotify - Cross-platform notification system',
            formatter_class=argparse.RawTextHelpFormatter
        )
        
        # Notifier options
        parser.add_argument('-g', '--growl', action='store_true',
                          help='Enable Growl notifications')
        parser.add_argument('-p', '--pushbullet', action='store_true',
                          help='Enable Pushbullet notifications')
        parser.add_argument('-n', '--nmd', action='store_true',
                          help='Enable NotifyMyDevice notifications')
        parser.add_argument('--ntfy', action='store_true',
                          help='Enable Ntfy notifications')
        parser.add_argument('--syslog', action='store_true',
                          help='Enable Syslog notifications')
                          
        # Disable options
        parser.add_argument('--no-growl', action='store_true',
                          help='Disable Growl notifications')
        parser.add_argument('--no-pushbullet', action='store_true',
                          help='Disable Pushbullet notifications')
        parser.add_argument('--no-nmd', action='store_true',
                          help='Disable NMD notifications')
        parser.add_argument('--no-ntfy', action='store_true',
                          help='Disable Ntfy notifications')
        parser.add_argument('--no-syslog', action='store_true',
                          help='Disable Syslog notifications')
                          
        # API keys
        parser.add_argument('--pushbullet-api', metavar='KEY',
                          help='Pushbullet API key')
        parser.add_argument('--nmd-api', metavar='KEY',
                          help='NotifyMyDevice API key')
                          
        # Growl options
        parser.add_argument('-a', '--app', metavar='NAME',
                          help='Application name for Growl')
        parser.add_argument('-e', '--event', metavar='EVENT',
                          help='Event name for Growl')
        parser.add_argument('-i', '--icon', metavar='PATH',
                          help='Icon path for Growl')
        parser.add_argument('--growl-host', metavar='HOST', nargs='*',
                          help='Growl server host(s)')
        parser.add_argument('--growl-port', metavar='PORT', type=int,
                          help='Growl server port')
        parser.add_argument('--sticky', action='store_true',
                          help='Make Growl notification sticky')
        parser.add_argument('-x', '--priority', metavar='LEVEL', type=int,
                          help='Notification priority')
                          
        # Ntfy options
        parser.add_argument('--ntfy-hosts', metavar='HOST', nargs='*',
                          help='Ntfy server host(s)')
        parser.add_argument('--ntfy-icon', metavar='URL',
                          help='Ntfy icon URL')
        parser.add_argument('--ntfy-priority', metavar='LEVEL', type=int,
                          help='Ntfy priority (1-5)')
        parser.add_argument('--ntfy-tags', metavar='TAG',
                          help='Ntfy tags')
        parser.add_argument('--ntfy-click', metavar='URL',
                          help='Ntfy click URL')
        parser.add_argument('--ntfy-attach', metavar='URL',
                          help='Ntfy attachment URL')
        parser.add_argument('--ntfy-filename', metavar='NAME',
                          help='Ntfy attachment filename')
        parser.add_argument('--ntfy-email', metavar='EMAIL',
                          help='Ntfy email address')
                          
        # Syslog options
        parser.add_argument('--syslog-server', metavar='SERVER', nargs='*',
                          help='Syslog server(s)')
        parser.add_argument('--syslog-severity', metavar='LEVEL',
                          default='info', help='Syslog severity')
        parser.add_argument('--syslog-facility', metavar='FACILITY',
                          default='daemon', help='Syslog facility')
                          
        # Server/Client options
        parser.add_argument('-s', '--server', action='store_true',
                          help='Start notification server')
        parser.add_argument('-r', '--server-as-router', action='store_true',
                          help='Start server as router')
        parser.add_argument('-H', '--server-host', metavar='HOST',
                          default='0.0.0.0', help='Server bind host')
        parser.add_argument('-P', '--server-port', metavar='PORT',
                          type=int, default=33000, help='Server bind port')
        parser.add_argument('-c', '--client', action='store_true',
                          help='Send via client')
        parser.add_argument('-so', '--to-server-only', action='store_true',
                          help='Send to server only')
                          
        # General options
        parser.add_argument('-t', '--timeout', metavar='SEC', type=int,
                          help='Notification timeout')
        parser.add_argument('-d', '--debug', action='store_true',
                          help='Enable debug mode')
        parser.add_argument('--callback', metavar='FUNC',
                          help='GNTP callback function')
        parser.add_argument('--config', metavar='FILE',
                          help='Configuration file path')
                          
        # Positional arguments
        parser.add_argument('TITLE', nargs='?', help='Notification title')
        parser.add_argument('MESSAGE', nargs='?', help='Notification message')
        
        return parser
        
    def run(self, args=None):
        """Run CLI with given arguments"""
        if args is None:
            args = sys.argv[1:]
            
        if not args:
            self.parser.print_help()
            return 0
            
        parsed_args = self.parser.parse_args(args)
        
        # Handle server mode
        if parsed_args.server or parsed_args.server_as_router:
            return self._run_server(parsed_args)
            
        # Handle client mode
        if parsed_args.client:
            return self._run_client(parsed_args)
            
        # Handle normal notification
        return self._run_notification(parsed_args)
        
    def _run_server(self, args):
        """Run in server mode"""
        config = ConfigManager(args.config)
        
        server = NotificationServer(
            host=args.server_host,
            port=args.server_port,
            config=config,
            as_router=args.server_as_router
        )
        
        try:
            server.start()
        except KeyboardInterrupt:
            print("\nShutting down server...")
            server.stop()
            
        return 0
        
    def _run_client(self, args):
        """Run in client mode"""
        if not args.TITLE or not args.MESSAGE:
            print("Error: TITLE and MESSAGE required for client mode")
            return 1
            
        client = NotificationClient(
            host=args.server_host if args.server_host != '0.0.0.0' else '127.0.0.1',
            port=args.server_port
        )
        
        success = client.send(args.TITLE, args.MESSAGE)
        client.close()
        
        return 0 if success else 1
        
    def _run_notification(self, args):
        """Run normal notification"""
        if not args.TITLE or not args.MESSAGE:
            print("Error: TITLE and MESSAGE required")
            return 1
            
        # Load config
        config = ConfigManager(args.config)
        manager = NotificationManager(config)
        
        # Prepare notifiers list
        notifiers = []
        
        # Handle explicit enables
        if args.growl:
            notifiers.append('growl')
            manager.enable_notifier('growl')
        if args.pushbullet:
            notifiers.append('pushbullet')
            manager.enable_notifier('pushbullet')
        if args.nmd:
            notifiers.append('nmd')
            manager.enable_notifier('nmd')
        if args.ntfy:
            notifiers.append('ntfy')
            manager.enable_notifier('ntfy')
        if args.syslog:
            notifiers.append('syslog')
            manager.enable_notifier('syslog')
            
        # Handle disables
        if args.no_growl:
            manager.disable_notifier('growl')
        if args.no_pushbullet:
            manager.disable_notifier('pushbullet')
        if args.no_nmd:
            manager.disable_notifier('nmd')
        if args.no_ntfy:
            manager.disable_notifier('ntfy')
        if args.no_syslog:
            manager.disable_notifier('syslog')
            
        # Handle to-server-only
        if args.to_server_only:
            for name in ['growl', 'pushbullet', 'nmd', 'ntfy', 'syslog']:
                manager.disable_notifier(name)
                
            client = NotificationClient(
                host=args.server_host if args.server_host != '0.0.0.0' else '127.0.0.1',
                port=args.server_port
            )
            success = client.send(args.TITLE, args.MESSAGE)
            client.close()
            return 0 if success else 1
            
        # Prepare kwargs
        kwargs = {
            'app': args.app,
            'event': args.event,
            'icon': args.icon,
            'sticky': args.sticky,
            'priority': args.priority,
            'timeout': args.timeout,
        }
        
        # Add notifier-specific options
        if 'growl' in notifiers or manager.notifiers['growl'].is_active():
            if args.growl_host:
                kwargs['host'] = args.growl_host
            if args.growl_port:
                kwargs['port'] = args.growl_port
                
        if 'pushbullet' in notifiers or manager.notifiers['pushbullet'].is_active():
            if args.pushbullet_api:
                kwargs['api_key'] = args.pushbullet_api
                
        if 'nmd' in notifiers or manager.notifiers['nmd'].is_active():
            if args.nmd_api:
                kwargs['api_key'] = args.nmd_api
                
        if 'ntfy' in notifiers or manager.notifiers['ntfy'].is_active():
            if args.ntfy_hosts:
                kwargs['servers'] = args.ntfy_hosts
            if args.ntfy_icon:
                kwargs['icon'] = args.ntfy_icon
            if args.ntfy_priority:
                kwargs['priority'] = args.ntfy_priority
            if args.ntfy_tags:
                kwargs['tags'] = args.ntfy_tags
            if args.ntfy_click:
                kwargs['click'] = args.ntfy_click
            if args.ntfy_attach:
                kwargs['attach'] = args.ntfy_attach
            if args.ntfy_filename:
                kwargs['filename'] = args.ntfy_filename
            if args.ntfy_email:
                kwargs['email'] = args.ntfy_email
                
        if 'syslog' in notifiers or manager.notifiers['syslog'].is_active():
            if args.syslog_server:
                kwargs['servers'] = args.syslog_server
            kwargs['severity'] = args.syslog_severity
            kwargs['facility'] = args.syslog_facility
            
        # Remove None values
        kwargs = {k: v for k, v in kwargs.items() if v is not None}
        
        # Send notification
        results = manager.send(
            args.TITLE,
            args.MESSAGE,
            notifiers=notifiers if notifiers else None,
            **kwargs
        )
        
        # Check results
        failed = [name for name, success in results.items() if not success]
        if failed:
            print(f"Failed to send via: {', '.join(failed)}")
            return 1
            
        return 0


def main():
    """Main entry point"""
    cli = CLI()
    return cli.run()


if __name__ == '__main__':
    sys.exit(main())