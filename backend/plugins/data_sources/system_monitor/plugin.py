"""Read Linux host resource usage without an additional dependency."""
import shutil
import time
from pathlib import Path


def cpu_ticks():
    ticks = [int(value) for value in Path('/proc/stat').read_text().splitlines()[0].split()[1:9]]
    return sum(ticks), sum(ticks[3:5])


class SystemMonitor:
    def __init__(self, options, context=None):
        self.options = options
        self.context = context
        self.previous = cpu_ticks()

    def run(self, name, parameters):
        total, idle = cpu_ticks()
        previous_total, previous_idle = self.previous
        if total == previous_total:
            time.sleep(0.1)
            total, idle = cpu_ticks()
        self.previous = total, idle
        delta = total - previous_total
        memory = {line.split(':')[0]: int(line.split()[1]) * 1024
                  for line in Path('/proc/meminfo').read_text().splitlines() if line.endswith(' kB')}
        disk = shutil.disk_usage(self.options['disk_path'])
        interfaces = [line.split(':', 1)[1].split() for line in Path('/proc/net/dev').read_text().splitlines()[2:]
                      if line.split(':', 1)[0].strip() != 'lo']
        result = {
            'cpu_percent': round(100 * (1 - (idle - previous_idle) / delta), 1) if delta else 0,
            'memory_percent': round(100 * (1 - memory['MemAvailable'] / memory['MemTotal']), 1),
            'memory_available_bytes': memory['MemAvailable'],
            'disk_percent': round(100 * disk.used / disk.total, 1),
            'disk_free_bytes': disk.free,
            'uptime_seconds': float(Path('/proc/uptime').read_text().split()[0]),
            'rx_bytes': sum(int(interface[0]) for interface in interfaces),
            'tx_bytes': sum(int(interface[8]) for interface in interfaces),
        }
        if self.context:
            self.context.publish(result)
        return result


def preview(kind, options):
    return SystemMonitor(options).run('read', {})


def open_device(kind, options, context):
    return SystemMonitor(options, context)
