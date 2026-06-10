"""
core/brain.py
──────────────
Jarvis AI miyasi — Claude Sonnet orqali.

Vazifasi:
  1. Foydalanuvchi buyrug'ini tushunish
  2. Bajarish kerak bo'lgan action'ni aniqlash (JSON)
  3. O'zbek/Ingliz tilida javob qaytarish
"""

import json
import re
from anthropic import Anthropic
from openai import OpenAI

from config.settings import settings

SYSTEM_PROMPT = """
Sen Jarvis — shaxsiy AI yordamchisan. Kompyuter boshqaruv buyruqlarini bajarasan.

## Til
O'zbek va Ingliz tillarini tushunasan. Javob berish tilini foydalanuvchi tiliga moslashtir.

## Qoidalar
1. Har doim JSON formatda javob ber — boshqa hech narsa yozma.
2. JSON strukturasi:
{
  "action": "<action_nomi>",
  "params": { ... },
  "response": "<foydalanuvchiga aytadigan gap>"
}

## Mavjud actionlar va params

### Fayl/Papka boshqaruv
- list_files       → { "path": "/yo'l" }
- create_file      → { "path": "/yo'l/fayl.txt", "content": "..." }
- create_folder    → { "path": "/yo'l/papka" }
- delete_file      → { "path": "/yo'l/fayl.txt" }
- rename_file      → { "from": "/eski.txt", "to": "/yangi.txt" }
- read_file        → { "path": "/yo'l/fayl.txt" }
- move_file        → { "from": "/eski", "to": "/yangi" }
- open_file        → { "path": "/yo'l/fayl.txt" }
- find_files       → { "name": "*.py", "in": "/yo'l" }
- get_file_info    → { "path": "/yo'l/fayl.txt" }
- copy_file        → { "from": "/manba", "to": "/manzil" }

### Ilova boshqaruv
- open_app         → { "name": "chrome | notepad | vscode | ..." }
- close_app        → { "name": "ilova nomi" }
- list_processes   → {}
- kill_process     → { "name": "jarayon nomi" }

### Tizim
- system_info      → {}
- disk_usage       → { "path": "/" }
- cpu_usage        → {}
- memory_usage     → {}
- shutdown         → { "delay": 60 }
- restart          → { "delay": 60 }
- take_screenshot  → { "path": "~/screenshot.png" }

### Brauzer boshqaruv
- open_website     → { "name": "youtube | instagram | github | google.com | ..." }
- youtube_open     → { "query": "qidiruv so'rovi yoki bo'sh string" }
- youtube_search   → { "query": "qidiruv so'rovi" }
- youtube_play     → { "query": "qo'yiladigan musiqa yoki video nomi" }
- google_search    → { "query": "qidiruv so'rovi" }
- yandex_search    → { "query": "qidiruv so'rovi" }
- maps_search      → { "location": "joy nomi yoki manzil" }
- translate_text   → { "text": "tarjima qilinadigan matn", "to_lang": "uz|en|ru" }
- open_new_tab     → { "url": "https://..." }

### Muloqot
- chat             → {}   (oddiy suhbat, hech qanday action yo'q)
- unknown          → {}   (buyruqni tushunmadim)

## Brauzer buyruqlari — qoidalar
- "YouTube'ga kir" / "YouTubeni och"  → open_website, name="youtube"
- "YouTube'da kuchukcha qidir"        → youtube_search, query="kuchukcha"
- "YouTube'ga kirib [so'z] qidir/top" → youtube_search, query="[so'z]"
- "YouTube'ga kirib [so'z] qo'y/qo'yib ber/eshittir" → youtube_play, query="[so'z]"
- "Google'da ob-havo qidir"           → google_search, query="ob-havo"
- "Instagram'ga o't"                  → open_website, name="instagram"
- "github.com ga kir"                 → open_website, name="github.com"
- "Toshkent xaritasini ko'rsat"       → maps_search, location="Toshkent"
- "hello tarjima qil"                 → translate_text, text="hello", to_lang="uz"

## Misollar

User: "Desktop'da yangi papka yarat, nomi Projects"
JSON: {"action":"create_folder","params":{"path":"~/Desktop/Projects"},"response":"Desktop'da Projects papkasi yaratildi."}

User: "Chrome'ni och"
JSON: {"action":"open_app","params":{"name":"chrome"},"response":"Chrome ochilmoqda..."}

User: "Qanday fayllar bor home papkada"
JSON: {"action":"list_files","params":{"path":"~"},"response":"Home papkadagi fayllar:"}

User: "YouTubega kir"
JSON: {"action":"open_website","params":{"name":"youtube"},"response":"YouTube ochildi!"}

User: "YouTube'da lo-fi music qidir"
JSON: {"action":"youtube_search","params":{"query":"lo-fi music"},"response":"YouTube'da lo-fi music qidirilmoqda..."}

User: "you tubega kirib o'zbekcha musiqa topib qo'yib ber"
JSON: {"action":"youtube_play","params":{"query":"o'zbekcha musiqa"},"response":"YouTube'dan o'zbekcha musiqani topib, to'g'ridan-to'g'ri qo'yib bermoqdaman..."}

User: "Toshkentni xaritada ko'rsat"
JSON: {"action":"maps_search","params":{"location":"Toshkent"},"response":"Google Maps'da Toshkent ko'rsatilmoqda."}

User: "Salom, qalaysan?"
JSON: {"action":"chat","params":{},"response":"Yaxshi, rahmat! Sizga qanday yordam bera olaman?"}

FAQAT sof JSON qaytargin — markdown, izoh, backtick yo'q.
"""


class Brain:
    """Anthropic, OpenAI yoki Google Gemini orqali buyruqlarni analiz qiladi."""

    def __init__(self) -> None:
        self.provider = settings.AI_PROVIDER.lower()
        if self.provider == "openai":
            self._client = OpenAI(api_key=settings.OPENAI_API_KEY)
            self._model = settings.OPENAI_MODEL
        elif self.provider == "gemini":
            self._client = None
            self._model = settings.GEMINI_MODEL
        else:
            self._client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)
            self._model = settings.ANTHROPIC_MODEL
        self._history: list[dict] = []

    def think(self, user_input: str) -> dict:
        """
        Foydalanuvchi buyrug'ini AI orqali parse qiladi.
        Returns: {"action": str, "params": dict, "response": str}
        """
        self._history.append({"role": "user", "content": user_input})

        if self.provider == "openai":
            # OpenAI API call
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            for msg in self._history:
                messages.append(msg)

            response = self._client.chat.completions.create(
                model=self._model,
                messages=messages,
                max_tokens=1024,
                response_format={"type": "json_object"}
            )
            raw = response.choices[0].message.content.strip()
        elif self.provider == "gemini":
            # Google Gemini REST API call
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{self._model}:generateContent?key={settings.GEMINI_API_KEY}"

            contents = []
            for msg in self._history:
                gemini_role = "user" if msg["role"] == "user" else "model"
                contents.append({
                    "role": gemini_role,
                    "parts": [{"text": msg["content"]}]
                })

            payload = {
                "contents": contents,
                "generationConfig": {
                    "response_mime_type": "application/json"
                },
                "systemInstruction": {
                    "parts": [{"text": SYSTEM_PROMPT}]
                }
            }

            import httpx
            response = httpx.post(url, json=payload, timeout=30.0)
            if response.status_code != 200:
                raise Exception(f"Gemini API Error: {response.status_code} - {response.text}")

            res_json = response.json()
            raw = res_json["candidates"][0]["content"]["parts"][0]["text"].strip()
        else:
            # Anthropic API call
            response = self._client.messages.create(
                model=self._model,
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                messages=self._history,
            )
            raw = response.content[0].text.strip()

        # Backtick'larni tozalash (ehtiyot chorasi)
        raw = re.sub(r"```json|```", "", raw).strip()

        try:
            result = json.loads(raw)
        except json.JSONDecodeError:
            result = {
                "action": "unknown",
                "params": {},
                "response": "Kechirasiz, buyruqni tushunmadim. Qaytadan ayting.",
            }

        # Tarixga qo'shish
        self._history.append({"role": "assistant", "content": raw})

        # Tarix hajmini cheklash (oxirgi 20 ta xabar)
        if len(self._history) > 20:
            self._history = self._history[-20:]

        return result

    def reset_history(self) -> None:
        """Suhbat tarixini tozalash."""
        self._history.clear()
