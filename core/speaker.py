"""
core/speaker.py
────────────────
Text-to-Speech engine (pyttsx3 — offline, cross-platform).

Windows  → SAPI5 voices
Linux    → eSpeak / Festival
macOS    → NSSpeechSynthesizer
"""

import threading
import pyttsx3
from rich.console import Console

from config.settings import settings

console = Console()


class Speaker:
    """Matnni ovozga aylantiradi."""

    def __init__(self) -> None:
        self._engine = pyttsx3.init()
        self._lock = threading.Lock()
        self._configure()

    def _configure(self) -> None:
        self._engine.setProperty("rate", settings.TTS_RATE)
        self._engine.setProperty("volume", settings.TTS_VOLUME)

        # Ovoz tanlash: O'zbek yoki Ingliz
        voices = self._engine.getProperty("voices")
        preferred = self._pick_voice(voices)
        if preferred:
            self._engine.setProperty("voice", preferred.id)

    def _pick_voice(self, voices):
        """Tilga mos ovozni tanla."""
        lang = settings.JARVIS_LANGUAGE.lower()

        # Uzbek ovoz (agar mavjud bo'lsa)
        if "uz" in lang:
            for v in voices:
                if "uz" in v.id.lower() or "uzbek" in (v.name or "").lower():
                    return v

        # Ingliz ovoz (default fallback)
        for v in voices:
            if "en" in v.id.lower() or "english" in (v.name or "").lower():
                return v

        # Birinchi mavjud ovoz
        return voices[0] if voices else None

    def speak(self, text: str, display: bool = True) -> None:
        """Matnni ovozda ayt. Thread-safe."""
        if display:
            console.print(f"\n[bold cyan]🤖 {settings.JARVIS_NAME}:[/bold cyan] {text}")

        if not settings.JARVIS_VOICE_ENABLED:
            return

        with self._lock:
            try:
                self._engine.say(text)
                self._engine.runAndWait()
            except Exception as e:
                console.print(f"[yellow]TTS warning:[/yellow] {e}")

    def speak_async(self, text: str) -> threading.Thread:
        """Non-blocking speak."""
        t = threading.Thread(target=self.speak, args=(text,), daemon=True)
        t.start()
        return t
