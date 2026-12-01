import os
import socket
from django.contrib.staticfiles.management.commands.runserver import Command as StaticRunserverCommand

def get_ip_address():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return '127.0.0.1'

class Command(StaticRunserverCommand):
    default_addr = '0.0.0.0'
    default_port = '8000'

    def inner_run(self, *args, **options):
        ip = get_ip_address()
        addrport = options.get('addrport') or getattr(self, 'port', None) or self.default_port
        addrport_str = str(addrport)
        port = addrport_str.split(':')[-1] if ':' in addrport_str else addrport_str

        banner = (
            "\n" + "=" * 70 + "\n"
            "  >>> TRANSPORT REQUESTS REST API PRONTA PARA USO!\n"
            "=" * 70 + "\n"
            f"  -> API ROOT (REDE):    http://{ip}:{port}/api/transport/\n"
            f"  -> API ROOT (LOCAL):   http://127.0.0.1:{port}/api/transport/\n"
            f"  -> HEALTH CHECK:       http://127.0.0.1:{port}/health/\n"
            "=" * 70 + "\n"
        )
        try:
            self.stdout.write(self.style.SUCCESS(banner))
        except UnicodeEncodeError:
            clean_banner = banner.encode('ascii', 'ignore').decode('ascii')
            self.stdout.write(self.style.SUCCESS(clean_banner))
        super().inner_run(*args, **options)
