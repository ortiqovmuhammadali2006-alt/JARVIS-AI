"""
skills/system_control.py
─────────────────────────
Ilova va tizim boshqaruv skill'lari.

Cross-platform: Windows, Linux, macOS.
"""

import os
import platform
import subprocess
import time
import psutil
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich import box

console = Console()
SYSTEM = platform.system()  # Windows | Linux | Darwin


# ── APP LAUNCHER ───────────────────────────────────────────────────────────────

# Ko'p ishlatiladigan ilovalar nomi → buyruq mapping
APP_MAP = {
    # Brauzerlar
    "chrome":      {"Windows": "chrome",          "Linux": "google-chrome", "Darwin": "Google Chrome"},
    "firefox":     {"Windows": "firefox",          "Linux": "firefox",       "Darwin": "Firefox"},
    "edge":        {"Windows": "msedge",           "Linux": "microsoft-edge","Darwin": "Microsoft Edge"},

    # Matn muharrirlari
    "notepad":     {"Windows": "notepad",          "Linux": "gedit",         "Darwin": "TextEdit"},
    "vscode":      {"Windows": "code",             "Linux": "code",          "Darwin": "Visual Studio Code"},
    "sublime":     {"Windows": "subl",             "Linux": "subl",          "Darwin": "Sublime Text"},

    # Terminal
    "terminal":    {"Windows": "cmd",              "Linux": "x-terminal-emulator", "Darwin": "Terminal"},
    "powershell":  {"Windows": "powershell",       "Linux": "bash",          "Darwin": "bash"},

    # Fayl menejeri
    "explorer":    {"Windows": "explorer",         "Linux": "nautilus",      "Darwin": "Finder"},
    "files":       {"Windows": "explorer",         "Linux": "nautilus",      "Darwin": "Finder"},

    # Office
    "word":        {"Windows": "winword",          "Linux": "libreoffice",   "Darwin": "Microsoft Word"},
    "excel":       {"Windows": "excel",            "Linux": "libreoffice",   "Darwin": "Microsoft Excel"},
    "powerpoint":  {"Windows": "powerpnt",         "Linux": "libreoffice",   "Darwin": "Microsoft PowerPoint"},

    # Media
    "vlc":         {"Windows": "vlc",              "Linux": "vlc",           "Darwin": "VLC"},
    "spotify":     {"Windows": "Spotify",          "Linux": "spotify",       "Darwin": "Spotify"},

    # Boshqalar
    "calculator":  {"Windows": "calc",             "Linux": "gnome-calculator","Darwin": "Calculator"},
    "paint":       {"Windows": "mspaint",          "Linux": "gimp",          "Darwin": "Preview"},
    "telegram":    {"Windows": "Telegram",         "Linux": "telegram-desktop","Darwin": "Telegram"},
    "discord":     {"Windows": "Discord",          "Linux": "discord",       "Darwin": "Discord"},
    "zoom":        {"Windows": "Zoom",             "Linux": "zoom",          "Darwin": "zoom.us"},
}


def open_app(name: str) -> str:
    """Ilova ochish."""
    key = name.lower().strip()
    cmd = None

    # Mapping'dan qidirish
    if key in APP_MAP:
        cmd = APP_MAP[key].get(SYSTEM, key)
    else:
        cmd = name  # To'g'ridan-to'g'ri ishlatish

    try:
        if SYSTEM == "Windows":
            subprocess.Popen(
                cmd,
                shell=True,
                creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP,
            )
        elif SYSTEM == "Darwin":
            subprocess.Popen(["open", "-a", cmd])
        else:
            subprocess.Popen([cmd], start_new_session=True)

        return f"✅ '{name}' ochildi."
    except FileNotFoundError:
        return f"❌ '{name}' topilmadi. Nomi to'g'riligini tekshiring."
    except Exception as e:
        return f"❌ Ochib bo'lmadi: {e}"


def close_app(name: str) -> str:
    """Ilova yopish (nomi bo'yicha jarayonni topib o'ldirish)."""
    killed = []
    for proc in psutil.process_iter(["pid", "name"]):
        if name.lower() in proc.info["name"].lower():
            try:
                proc.terminate()
                killed.append(proc.info["name"])
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

    if killed:
        return f"✅ Yopildi: {', '.join(set(killed))}"
    return f"❌ '{name}' topilmadi."


def kill_process(name: str) -> str:
    """Jarayonni majburiy to'xtatish."""
    killed = []
    for proc in psutil.process_iter(["pid", "name"]):
        if name.lower() in proc.info["name"].lower():
            try:
                proc.kill()
                killed.append(proc.info["name"])
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

    if killed:
        return f"✅ To'xtatildi: {', '.join(set(killed))}"
    return f"❌ '{name}' jarayoni topilmadi."


def list_processes() -> str:
    """Ishlab turgan ilovalar ro'yxati (CPU bo'yicha top 15)."""
    procs = []
    for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
        try:
            procs.append(proc.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    # CPU bo'yicha saralash
    procs = sorted(procs, key=lambda p: p.get("cpu_percent", 0), reverse=True)[:15]

    table = Table(box=box.SIMPLE, show_header=True, header_style="bold yellow")
    table.add_column("PID", width=8, justify="right")
    table.add_column("Nom", style="cyan")
    table.add_column("CPU %", justify="right", style="red")
    table.add_column("RAM %", justify="right", style="green")

    for p in procs:
        table.add_row(
            str(p["pid"]),
            p["name"][:30],
            f"{p.get('cpu_percent', 0):.1f}",
            f"{p.get('memory_percent', 0):.1f}",
        )

    console.print(table)
    return f"Jami {len(procs)} ta jarayon ko'rsatildi (CPU bo'yicha top 15)."


# ── SYSTEM INFO ────────────────────────────────────────────────────────────────

def system_info() -> str:
    """Tizim haqida to'liq ma'lumot."""
    uname = platform.uname()
    boot = datetime.fromtimestamp(psutil.boot_time())
    uptime = datetime.now() - boot

    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    info = (
        f"💻 **Tizim ma'lumoti**\n"
        f"  OS:        {uname.system} {uname.release}\n"
        f"  Kompyuter: {uname.node}\n"
        f"  Protsessor:{uname.processor or uname.machine}\n"
        f"  CPU yadro: {psutil.cpu_count(logical=False)} fizik / {psutil.cpu_count()} mantiqiy\n"
        f"\n"
        f"📊 **Joriy holat**\n"
        f"  CPU:   {cpu:.1f}%\n"
        f"  RAM:   {mem.percent:.1f}% ({_fmt(mem.used)} / {_fmt(mem.total)})\n"
        f"  Disk:  {disk.percent:.1f}% ({_fmt(disk.used)} / {_fmt(disk.total)})\n"
        f"\n"
        f"⏱️  Ishlayapti: {str(uptime).split('.')[0]}\n"
        f"  Yoqilgan:  {boot:%d.%m.%Y %H:%M}\n"
    )
    return info


def cpu_usage() -> str:
    percent = psutil.cpu_percent(interval=1)
    freq = psutil.cpu_freq()
    bar = _progress_bar(percent)
    result = f"🖥️  CPU: {bar} {percent:.1f}%"
    if freq:
        result += f"\n  Chastota: {freq.current:.0f} MHz (max {freq.max:.0f} MHz)"
    return result


def memory_usage() -> str:
    mem = psutil.virtual_memory()
    swap = psutil.swap_memory()
    bar = _progress_bar(mem.percent)
    return (
        f"🧠 RAM: {bar} {mem.percent:.1f}%\n"
        f"  Ishlatilgan: {_fmt(mem.used)} / {_fmt(mem.total)}\n"
        f"  Bo'sh:       {_fmt(mem.available)}\n"
        f"  Swap:        {swap.percent:.1f}% ({_fmt(swap.used)} / {_fmt(swap.total)})"
    )


def disk_usage(path: str = "/") -> str:
    if platform.system() == "Windows" and path == "/":
        path = "C:\\"
    try:
        disk = psutil.disk_usage(path)
        bar = _progress_bar(disk.percent)
        return (
            f"💾 Disk ({path}): {bar} {disk.percent:.1f}%\n"
            f"  Ishlatilgan: {_fmt(disk.used)}\n"
            f"  Bo'sh:       {_fmt(disk.free)}\n"
            f"  Jami:        {_fmt(disk.total)}"
        )
    except Exception as e:
        return f"❌ Disk ma'lumoti olinmadi: {e}"


def take_screenshot(path: str = "~/screenshot.png") -> str:
    try:
        import pyautogui
        from pathlib import Path
        target = Path(os.path.expanduser(path))
        target.parent.mkdir(parents=True, exist_ok=True)
        img = pyautogui.screenshot()
        img.save(str(target))
        return f"📸 Screenshot saqlandi: {target}"
    except Exception as e:
        return f"❌ Screenshot olinmadi: {e}"


def shutdown(delay: int = 60) -> str:
    if SYSTEM == "Windows":
        os.system(f"shutdown /s /t {delay}")
    elif SYSTEM == "Darwin":
        os.system(f"sudo shutdown -h +{delay//60}")
    else:
        os.system(f"sudo shutdown -h +{delay//60}")
    return f"⚠️  Kompyuter {delay} soniyadan keyin o'chadi. Bekor qilish: shutdown -a"


def restart(delay: int = 60) -> str:
    if SYSTEM == "Windows":
        os.system(f"shutdown /r /t {delay}")
    elif SYSTEM == "Darwin":
        os.system(f"sudo shutdown -r +{delay//60}")
    else:
        os.system(f"sudo shutdown -r +{delay//60}")
    return f"🔄 Kompyuter {delay} soniyadan keyin qayta ishga tushadi."


# ── Helpers ────────────────────────────────────────────────────────────────────

def _fmt(bytes_: int) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if bytes_ < 1024:
            return f"{bytes_:.1f} {unit}"
        bytes_ /= 1024
    return f"{bytes_:.1f} PB"


def _progress_bar(percent: float, width: int = 20) -> str:
    filled = int(width * percent / 100)
    bar = "█" * filled + "░" * (width - filled)
    return f"[{bar}]"
