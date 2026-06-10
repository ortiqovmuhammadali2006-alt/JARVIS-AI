"""
core/listener.py
─────────────────
Speech-to-Text engine.

Supports:
  - Google STT (online, bepul, O'zbek + Ingliz)
  - OpenAI Whisper (online, aniq)
  - Sphinx (offline, faqat Ingliz)
"""

import speech_recognition as sr
from rich.console import Console

from config.settings import settings

console = Console()


class Listener:
    """Mikrofon orqali ovozni tinglaydi va matnni qaytaradi."""

    LANG_MAP = {
        "uz": "uz-UZ",
        "en": "en-US",
        "ru": "ru-RU",
        "uz+en": "uz-UZ",   # primary
    }

    def __init__(self) -> None:
        self.recognizer = sr.Recognizer()
        self.recognizer.pause_threshold = 0.8     # so'z orasidagi pauza
        self.recognizer.energy_threshold = 300    # mikrofon sezgirligi
        self.recognizer.dynamic_energy_threshold = True
        self.lang = self.LANG_MAP.get(settings.JARVIS_LANGUAGE, "uz-UZ")

    def listen(self, timeout: int = 5, phrase_limit: int = 15) -> str | None:
        """
        Mikrofon'dan ovoz oladi.
        Returns: matn yoki None (eshitilmasa)
        """
        with sr.Microphone() as source:
            console.print("[dim]🎤 Tinglamoqda...[/dim]", end="\r")
            try:
                # Fon shovqinini moslashtirish
                self.recognizer.adjust_for_ambient_noise(source, duration=0.3)
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_limit,
                )
            except sr.WaitTimeoutError:
                return None

        return self._recognize(audio)

    def _recognize(self, audio: sr.AudioData) -> str | None:
        """Audio → matn."""
        engine = settings.STT_ENGINE.lower()

        try:
            if engine == "whisper" and settings.OPENAI_API_KEY:
                return self._whisper(audio)
            elif engine == "sphinx":
                return self._sphinx(audio)
            else:
                return self._google(audio)
        except sr.UnknownValueError:
            return None
        except sr.RequestError as e:
            console.print(f"[red]STT xatosi:[/red] {e}")
            return None

    def _google(self, audio: sr.AudioData) -> str | None:
        """Google STT — O'zbek va Ingliz."""
        # Avval asosiy tilda sinab ko'r
        try:
            return self.recognizer.recognize_google(audio, language=self.lang)
        except sr.UnknownValueError:
            pass

        # Ingliz tili fallback
        if self.lang != "en-US":
            try:
                return self.recognizer.recognize_google(audio, language="en-US")
            except sr.UnknownValueError:
                pass
        return None

    def _whisper(self, audio: sr.AudioData) -> str | None:
        """OpenAI Whisper — eng aniq, ko'p til."""
        import openai, io
        client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        wav_data = io.BytesIO(audio.get_wav_data())
        wav_data.name = "audio.wav"
        result = client.audio.transcriptions.create(
            model="whisper-1",
            file=wav_data,
            language="uz" if "uz" in settings.JARVIS_LANGUAGE else "en",
        )
        return result.text.strip() or None

    def _sphinx(self, audio: sr.AudioData) -> str | None:
        """CMU Sphinx — offline, faqat Ingliz."""
        return self.recognizer.recognize_sphinx(audio)
