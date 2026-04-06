"""
plugins/sysmon_plugin.py — System Monitor Plugin
Reports CPU, RAM, disk, battery, and network stats.
Requires: pip install psutil
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from plugins.plugin_base import JarvisPlugin, PluginResult
from utils.logger import log

try:
    import psutil
    PSUTIL_OK = True
except ImportError:
    PSUTIL_OK = False


class SysMonPlugin(JarvisPlugin):
    name        = "sysmon"
    description = "System resource monitor — CPU, RAM, disk, battery"
    triggers    = [
        "system status", "cpu", "memory", "ram", "disk", "battery",
        "how is my system", "system health", "system info", "performance"
    ]
    version     = "1.0.0"
    author      = "Jarvis System"

    def handle(self, user_input: str, params: dict) -> PluginResult:
        if not PSUTIL_OK:
            return PluginResult(
                speech="psutil is not installed. Run: pip install psutil",
                success=False,
            )

        text = user_input.lower()
        try:
            if "cpu" in text:
                return self._cpu()
            elif "memory" in text or "ram" in text:
                return self._memory()
            elif "disk" in text:
                return self._disk()
            elif "battery" in text:
                return self._battery()
            else:
                return self._full_report()
        except Exception as e:
            log(f"SysMonPlugin error: {e}")
            return PluginResult(speech=f"System monitor error: {e}", success=False)

    # ── Individual metrics ────────────────────────────────

    def _cpu(self) -> PluginResult:
        usage = psutil.cpu_percent(interval=1)
        freq  = psutil.cpu_freq()
        cores = psutil.cpu_count(logical=False)
        lcores = psutil.cpu_count(logical=True)
        speech = f"CPU usage is {usage}% across {cores} physical cores."
        display = (f"🖥️  CPU: {usage}% | "
                   f"{freq.current:.0f} MHz | "
                   f"{cores}C / {lcores}T")
        return PluginResult(
            speech=speech, display=display,
            data={"cpu_percent": usage, "freq_mhz": freq.current}
        )

    def _memory(self) -> PluginResult:
        vm = psutil.virtual_memory()
        used_gb  = vm.used  / 1e9
        total_gb = vm.total / 1e9
        speech = (f"RAM usage is {vm.percent}%, "
                  f"{used_gb:.1f} of {total_gb:.1f} gigabytes used.")
        display = f"🧠 RAM: {vm.percent}% | {used_gb:.1f}/{total_gb:.1f} GB"
        return PluginResult(
            speech=speech, display=display,
            data={"ram_percent": vm.percent, "used_gb": round(used_gb, 2)}
        )

    def _disk(self) -> PluginResult:
        disk = psutil.disk_usage("/")
        free_gb  = disk.free  / 1e9
        total_gb = disk.total / 1e9
        speech = (f"Disk usage is {disk.percent}%. "
                  f"{free_gb:.1f} gigabytes free of {total_gb:.1f}.")
        display = f"💾 Disk: {disk.percent}% | {free_gb:.1f}/{total_gb:.1f} GB free"
        return PluginResult(
            speech=speech, display=display,
            data={"disk_percent": disk.percent, "free_gb": round(free_gb, 2)}
        )

    def _battery(self) -> PluginResult:
        bat = psutil.sensors_battery()
        if bat is None:
            return PluginResult(speech="No battery detected on this system.", success=False)
        status = "charging" if bat.power_plugged else "discharging"
        speech = f"Battery is at {bat.percent:.0f}% and {status}."
        display = f"🔋 Battery: {bat.percent:.0f}% ({status})"
        return PluginResult(speech=speech, display=display,
                            data={"battery_pct": bat.percent, "plugged": bat.power_plugged})

    def _full_report(self) -> PluginResult:
        cpu  = psutil.cpu_percent(interval=0.5)
        vm   = psutil.virtual_memory()
        disk = psutil.disk_usage("/")
        bat  = psutil.sensors_battery()

        bat_str = f"{bat.percent:.0f}%" if bat else "N/A"
        speech = (
            f"System status: CPU at {cpu}%, "
            f"RAM at {vm.percent}%, "
            f"Disk at {disk.percent}%, "
            f"Battery at {bat_str}."
        )
        display = (
            f"🖥️  CPU: {cpu}%  |  🧠 RAM: {vm.percent}%  |  "
            f"💾 Disk: {disk.percent}%  |  🔋 {bat_str}"
        )
        data = {
            "cpu": cpu, "ram": vm.percent,
            "disk": disk.percent,
            "battery": bat.percent if bat else None
        }
        return PluginResult(speech=speech, display=display, data=data)
