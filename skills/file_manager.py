"""
skills/file_manager.py
───────────────────────
Fayl va papka boshqaruv skill'lari.

Barcha amallar xavfsiz: yo'q faylga kirish, huquq xatolari
va boshqa muammolar uchun tushunarli xabar qaytaradi.
"""

import os
import shutil
import glob
import subprocess
import platform
from datetime import datetime
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich import box

console = Console()


def _expand(path: str) -> Path:
    """~/... va env var'larni kengaytiradi."""
    return Path(os.path.expandvars(os.path.expanduser(path)))


def _size_fmt(size_bytes: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


# ── LIST FILES ─────────────────────────────────────────────────────────────────

def list_files(path: str = "~") -> str:
    target = _expand(path)
    if not target.exists():
        return f"❌ Yo'l topilmadi: {path}"
    if not target.is_dir():
        return f"❌ Bu papka emas: {path}"

    entries = sorted(target.iterdir(), key=lambda e: (not e.is_dir(), e.name.lower()))
    if not entries:
        return f"📂 {target} — bo'sh papka."

    table = Table(box=box.SIMPLE, show_header=True, header_style="bold magenta")
    table.add_column("Tur", width=4, justify="center")
    table.add_column("Nom", style="cyan")
    table.add_column("Hajm", justify="right", style="green")
    table.add_column("O'zgartirilgan", style="dim")

    for entry in entries:
        try:
            stat = entry.stat()
            size = _size_fmt(stat.st_size) if entry.is_file() else "—"
            mtime = datetime.fromtimestamp(stat.st_mtime).strftime("%d.%m.%Y %H:%M")
            icon = "📁" if entry.is_dir() else "📄"
            table.add_row(icon, entry.name, size, mtime)
        except PermissionError:
            table.add_row("🔒", entry.name, "—", "—")
        except (FileNotFoundError, OSError):
            table.add_row("🔗", entry.name, "—", "—")

    console.print(table)
    return f"📂 {target} — {len(entries)} ta element."


# ── CREATE FILE ────────────────────────────────────────────────────────────────

def create_file(path: str, content: str = "") -> str:
    target = _expand(path)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return f"✅ Fayl yaratildi: {target}"
    except PermissionError:
        return f"❌ Ruxsat yo'q: {target}"
    except Exception as e:
        return f"❌ Xato: {e}"


# ── CREATE FOLDER ──────────────────────────────────────────────────────────────

def create_folder(path: str) -> str:
    target = _expand(path)
    try:
        target.mkdir(parents=True, exist_ok=True)
        return f"✅ Papka yaratildi: {target}"
    except PermissionError:
        return f"❌ Ruxsat yo'q: {target}"
    except Exception as e:
        return f"❌ Xato: {e}"


# ── DELETE FILE ────────────────────────────────────────────────────────────────

def delete_file(path: str) -> str:
    target = _expand(path)
    if not target.exists():
        return f"❌ Topilmadi: {target}"
    try:
        if target.is_dir():
            shutil.rmtree(target)
            return f"🗑️ Papka o'chirildi: {target}"
        else:
            target.unlink()
            return f"🗑️ Fayl o'chirildi: {target}"
    except PermissionError:
        return f"❌ Ruxsat yo'q: {target}"
    except Exception as e:
        return f"❌ Xato: {e}"


# ── RENAME / MOVE ──────────────────────────────────────────────────────────────

def rename_file(from_path: str, to_path: str) -> str:
    src = _expand(from_path)
    dst = _expand(to_path)
    if not src.exists():
        return f"❌ Topilmadi: {src}"
    try:
        src.rename(dst)
        return f"✅ Nomi o'zgartirildi: {src.name} → {dst.name}"
    except Exception as e:
        return f"❌ Xato: {e}"


def move_file(from_path: str, to_path: str) -> str:
    src = _expand(from_path)
    dst = _expand(to_path)
    if not src.exists():
        return f"❌ Topilmadi: {src}"
    try:
        shutil.move(str(src), str(dst))
        return f"✅ Ko'chirildi: {src} → {dst}"
    except Exception as e:
        return f"❌ Xato: {e}"


def copy_file(from_path: str, to_path: str) -> str:
    src = _expand(from_path)
    dst = _expand(to_path)
    if not src.exists():
        return f"❌ Topilmadi: {src}"
    try:
        if src.is_dir():
            shutil.copytree(str(src), str(dst))
        else:
            shutil.copy2(str(src), str(dst))
        return f"✅ Nusxa olindi: {src} → {dst}"
    except Exception as e:
        return f"❌ Xato: {e}"


# ── READ FILE ──────────────────────────────────────────────────────────────────

def read_file(path: str) -> str:
    target = _expand(path)
    if not target.exists():
        return f"❌ Topilmadi: {target}"
    if not target.is_file():
        return f"❌ Bu fayl emas: {target}"
    try:
        content = target.read_text(encoding="utf-8", errors="replace")
        lines = content.splitlines()
        # Katta fayllar uchun cheklash
        if len(lines) > 100:
            preview = "\n".join(lines[:100])
            return f"📄 {target.name} (faqat 100 qator):\n\n{preview}\n\n... va yana {len(lines)-100} qator"
        return f"📄 {target.name}:\n\n{content}"
    except Exception as e:
        return f"❌ O'qib bo'lmadi: {e}"


# ── OPEN FILE ──────────────────────────────────────────────────────────────────

def open_file(path: str) -> str:
    target = _expand(path)
    if not target.exists():
        return f"❌ Topilmadi: {target}"
    try:
        system = platform.system()
        if system == "Windows":
            os.startfile(str(target))
        elif system == "Darwin":
            subprocess.Popen(["open", str(target)])
        else:
            subprocess.Popen(["xdg-open", str(target)])
        return f"✅ Ochildi: {target.name}"
    except Exception as e:
        return f"❌ Ochib bo'lmadi: {e}"


# ── FIND FILES ─────────────────────────────────────────────────────────────────

def find_files(name: str = "*", in_path: str = "~") -> str:
    search_dir = _expand(in_path)
    pattern = str(search_dir / "**" / name)
    matches = glob.glob(pattern, recursive=True)

    if not matches:
        return f"🔍 '{name}' topilmadi: {search_dir}"

    matches = matches[:50]  # Max 50 ta natija
    result = f"🔍 {len(matches)} ta topildi:\n"
    for m in matches:
        result += f"  • {m}\n"
    return result.rstrip()


# ── FILE INFO ──────────────────────────────────────────────────────────────────

def get_file_info(path: str) -> str:
    target = _expand(path)
    if not target.exists():
        return f"❌ Topilmadi: {target}"
    try:
        stat = target.stat()
        info = (
            f"📋 **{target.name}**\n"
            f"  Yo'l:           {target}\n"
            f"  Tur:            {'Papka' if target.is_dir() else 'Fayl'}\n"
            f"  Hajm:           {_size_fmt(stat.st_size)}\n"
            f"  Yaratilgan:     {datetime.fromtimestamp(stat.st_ctime):%d.%m.%Y %H:%M}\n"
            f"  O'zgartirilgan: {datetime.fromtimestamp(stat.st_mtime):%d.%m.%Y %H:%M}\n"
        )
        if target.is_file():
            info += f"  Kengaytma:      {target.suffix or 'yo\'q'}\n"
        return info
    except Exception as e:
        return f"❌ Xato: {e}"
