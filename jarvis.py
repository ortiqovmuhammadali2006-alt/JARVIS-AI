"""
jarvis.py
──────────
JARVIS — Personal AI Assistant
===============================

Ishga tushirish:
  python jarvis.py           → ovoz + matn rejimi
  python jarvis.py --text    → faqat matn rejimi
  python jarvis.py --help    → yordam
"""

import argparse
import sys
import time
import logging
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich import box
from dotenv import load_dotenv

load_dotenv()

# Sys path'ga project papkasini qo'shish
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import settings
from core.brain import Brain
from core.executor import Executor

console = Console()

# ── Logging ────────────────────────────────────────────────────────────────────
# Logs papkasini yaratish
Path("logs").mkdir(exist_ok=True)

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("logs/jarvis.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger("jarvis")


# ── Banner ──────────────────────────────────────────────────────────────────────

def print_banner() -> None:
    banner = Text()
    banner.append("  ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗\n", style="bold cyan")
    banner.append("  ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝\n", style="bold cyan")
    banner.append("  ██║███████║██████╔╝██║   ██║██║███████╗\n", style="bold blue")
    banner.append("  ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║\n", style="bold blue")
    banner.append("  ██║██║  ██║██║  ██║ ╚████╔╝ ██║███████║\n", style="bold magenta")
    banner.append("  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝\n", style="bold magenta")
    banner.append("\n  ALI'S JARVIS AI  •  v1.0", style="dim")

    console.print(Panel(banner, box=box.DOUBLE, border_style="cyan", padding=(0, 2)))
    provider_lower = settings.AI_PROVIDER.lower()
    if provider_lower == "openai":
        active_model = settings.OPENAI_MODEL
    elif provider_lower == "gemini":
        active_model = settings.GEMINI_MODEL
    else:
        active_model = settings.ANTHROPIC_MODEL
    console.print(f"  🌐 Til: [cyan]{settings.JARVIS_LANGUAGE}[/]  |  "
                  f"🔊 Ovoz: [cyan]{'on' if settings.JARVIS_VOICE_ENABLED else 'off'}[/]  |  "
                  f"🤖 Provayder: [cyan]{settings.AI_PROVIDER.upper()}[/]  |  "
                  f"🧠 Model: [cyan]{active_model}[/]")
    console.print()


def print_help() -> None:
    console.print(Panel(
        "[bold]Buyruq misollari:[/]\n"
        "  [cyan]Desktop'da Projects papkasi yarat[/]\n"
        "  [cyan]Home papkasidagi fayllarni ko'rsat[/]\n"
        "  [cyan]Chrome'ni och[/]\n"
        "  [cyan]report.txt ni o'qi[/]\n"
        "  [cyan]CPU va RAM holatini ko'rsat[/]\n"
        "  [cyan]Screenshot ol[/]\n\n"
        "[dim]Maxsus buyruqlar:[/]\n"
        "  [yellow]yordam[/] — bu menyuni ko'rsat\n"
        "  [yellow]tarix[/]  — suhbat tarixini tozala\n"
        "  [yellow]chiqish[/] — Jarvis'ni to'xtat",
        title="📖 Yordam",
        border_style="yellow",
        box=box.ROUNDED,
    ))


# ── Core loop ───────────────────────────────────────────────────────────────────

class Jarvis:
    def __init__(self, voice_mode: bool = True) -> None:
        self.voice_mode = voice_mode and settings.JARVIS_VOICE_ENABLED
        self.brain = Brain()
        self.executor = Executor()
        self._speaker = None
        self._listener = None

        if self.voice_mode:
            self._init_voice()

    def _init_voice(self) -> None:
        """Ovoz modullari — import xatosini yumshoq ushlab olish."""
        try:
            from core.speaker import Speaker
            self._speaker = Speaker()
            console.print("[green]✅ TTS (matn→ovoz) tayyor[/]")
        except Exception as e:
            console.print(f"[yellow]⚠️  TTS yuklanmadi:[/] {e}")
            self.voice_mode = False

        try:
            from core.listener import Listener
            self._listener = Listener()
            console.print("[green]✅ STT (ovoz→matn) tayyor[/]")
        except Exception as e:
            console.print(f"[yellow]⚠️  STT yuklanmadi:[/] {e}")

    def _speak(self, text: str) -> None:
        if self._speaker and self.voice_mode:
            self._speaker.speak_async(text)

    def _listen(self) -> str | None:
        if self._listener:
            return self._listener.listen()
        return None

    def _get_input(self) -> str | None:
        """Ovoz yoki klaviatura orqali input."""
        if self.voice_mode and self._listener:
            console.print("[dim]🎤 Gapiring yoki ⌨️  yozing (Enter)...[/]", end=" ")
            # Ovoz va matn bir vaqtda — threading bilan
            import threading
            text_result = [None]
            voice_result = [None]
            done = threading.Event()

            def text_input():
                try:
                    val = input()
                    if val.strip():
                        text_result[0] = val.strip()
                        done.set()
                except EOFError:
                    done.set()

            def voice_input():
                val = self._listen()
                if val:
                    voice_result[0] = val
                    done.set()

            t1 = threading.Thread(target=text_input, daemon=True)
            t2 = threading.Thread(target=voice_input, daemon=True)
            t1.start()
            t2.start()
            done.wait(timeout=30)

            if voice_result[0]:
                console.print(f"\n[dim]🎤 Eshitildi:[/] [italic]{voice_result[0]}[/]")
                return voice_result[0]
            return text_result[0]
        else:
            # Faqat matn rejimi
            console.print(f"\n[bold green]Siz ▶[/] ", end="")
            try:
                return input().strip() or None
            except EOFError:
                return None

    def _handle_system_commands(self, cmd: str) -> bool:
        """Ichki buyruqlarni qayta ishlash. True = qaytadan so'ra."""
        low = cmd.lower().strip()
        if low in ("chiqish", "exit", "quit", "bye", "xayr"):
            self._speak("Xayr! Ko'rishguncha.")
            console.print("\n[bold cyan]👋 Xayr![/bold cyan]")
            sys.exit(0)
        if low in ("yordam", "help", "?"):
            print_help()
            return True
        if low in ("tarix", "clear history", "tozala"):
            self.brain.reset_history()
            console.print("[green]✅ Suhbat tarixi tozalandi.[/]")
            return True
        return False

    def process(self, command: str) -> None:
        """Buyruqni to'liq pipeline orqali o'tkazish."""
        if self._handle_system_commands(command):
            return

        # 1. AI bilan o'ylash
        with console.status("[bold cyan]🧠 O'ylamoqda...[/]", spinner="dots"):
            parsed = self.brain.think(command)

        action = parsed.get("action", "unknown")
        params = parsed.get("params", {})
        ai_response = parsed.get("response", "")

        log.info(f"Action: {action} | Params: {params}")

        # 2. Action bajarish
        skill_result = ""
        if action not in ("chat", "unknown"):
            with console.status(f"[bold yellow]⚙️  {action} bajarilmoqda...[/]", spinner="dots2"):
                skill_result = self.executor.execute(action, params)

        # 3. Natijani ko'rsatish
        if skill_result:
            console.print(f"\n[bold green]📋 Natija:[/]\n{skill_result}")

        # 4. AI javobi
        if ai_response:
            console.print(f"\n[bold cyan]🤖 {settings.JARVIS_NAME}:[/bold cyan] {ai_response}")
            self._speak(ai_response)

    def run(self) -> None:
        """Asosiy event loop."""
        print_banner()

        greeting = f"Salom! Men {settings.JARVIS_NAME}. Kompyuteringizni boshqarishga tayyorman. Nima qilishimni xohlaysiz?"
        console.print(f"[bold cyan]🤖 {settings.JARVIS_NAME}:[/bold cyan] {greeting}\n")
        self._speak(greeting)

        while True:
            try:
                user_input = self._get_input()

                if not user_input:
                    continue

                self.process(user_input)

            except KeyboardInterrupt:
                console.print("\n[yellow]Ctrl+C bosildi. Chiqish uchun 'chiqish' yozing.[/]")
            except Exception as e:
                log.exception("Kutilmagan xato")
                console.print(f"\n[red]❌ Xato:[/red] {e}")


# ── Entry point ────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="JARVIS — Personal AI Assistant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--text", "-t",
        action="store_true",
        help="Faqat matn rejimi (mikrofon ishlatilmaydi)",
    )
    parser.add_argument(
        "--no-voice",
        action="store_true",
        help="Ovozli javobni o'chirish",
    )
    args = parser.parse_args()

    if args.no_voice:
        settings.JARVIS_VOICE_ENABLED = False


    voice_mode = not args.text and settings.JARVIS_VOICE_ENABLED

    jarvis = Jarvis(voice_mode=voice_mode)
    jarvis.run()


if __name__ == "__main__":
    main()
