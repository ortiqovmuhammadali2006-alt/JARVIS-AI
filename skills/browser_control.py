"""
skills/browser_control.py
──────────────────────────
Brauzer boshqaruv skill'lari.

Funksiyalar:
  - Saytga kirish (URL yoki nom bilan)
  - YouTube qidirish / video ochish
  - Google qidirish
  - Yangi tab ochish
  - Cross-platform: Windows, Linux, macOS
"""

import webbrowser
import urllib.parse
import subprocess
import platform
from rich.console import Console

console = Console()
SYSTEM = platform.system()

# ── Ma'lum saytlar shortcut'lari ───────────────────────────────────────────────
SITE_MAP: dict[str, str] = {
    # Video
    "youtube":      "https://youtube.com",
    "ютуб":         "https://youtube.com",
    "youtu":        "https://youtube.com",

    # Ijtimoiy tarmoqlar
    "instagram":    "https://instagram.com",
    "facebook":     "https://facebook.com",
    "twitter":      "https://twitter.com",
    "x":            "https://x.com",
    "telegram":     "https://web.telegram.org",
    "tiktok":       "https://tiktok.com",
    "linkedin":     "https://linkedin.com",

    # Qidiruv
    "google":       "https://google.com",
    "bing":         "https://bing.com",
    "yandex":       "https://yandex.com",

    # Tech / Dev
    "github":       "https://github.com",
    "stackoverflow":"https://stackoverflow.com",
    "chatgpt":      "https://chat.openai.com",
    "claude":       "https://claude.ai",

    # Ko'ngilochar
    "netflix":      "https://netflix.com",
    "spotify":      "https://open.spotify.com",
    "twitch":       "https://twitch.tv",

    # Xabar
    "gmail":        "https://mail.google.com",
    "outlook":      "https://outlook.live.com",

    # Boshqa
    "wikipedia":    "https://wikipedia.org",
    "amazon":       "https://amazon.com",
    "maps":         "https://maps.google.com",
    "translate":    "https://translate.google.com",
}


def _open_url(url: str) -> None:
    """URL'ni default brauzerda ochish."""
    webbrowser.open(url, new=2)   # new=2 → yangi tab


def _open_url_chrome(url: str) -> bool:
    """
    Chrome'ni --autoplay-policy=no-user-gesture-required flag bilan ochish.
    YouTube autoplay uchun kerak. Muvaffaqiyatli bo'lsa True qaytaradi.
    """
    import os
    chrome_paths = {
        "Windows": [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        ],
        "Linux": [
            "/usr/bin/google-chrome",
            "/usr/bin/chromium-browser",
            "/usr/bin/chromium",
        ],
        "Darwin": [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        ],
    }

    for path in chrome_paths.get(SYSTEM, []):
        if os.path.exists(path):
            try:
                subprocess.Popen([
                    path,
                    "--autoplay-policy=no-user-gesture-required",
                    url
                ])
                return True
            except Exception:
                continue
    return False


# ── PUBLIC FUNCTIONS ────────────────────────────────────────────────────────────

def open_website(name: str) -> str:
    """
    Saytni ochish — nom yoki URL bo'yicha.

    Misollar:
      open_website("youtube")         → https://youtube.com
      open_website("github.com")      → https://github.com
      open_website("openai.com")      → https://openai.com
    """
    key = name.lower().strip().rstrip("/")

    # 1. Ma'lum shortcut'lardan qidirish
    if key in SITE_MAP:
        url = SITE_MAP[key]
        _open_url(url)
        return f"✅ {name.capitalize()} ochildi: {url}"

    # 2. URL formatida kelsa — to'g'ridan-to'g'ri
    if key.startswith(("http://", "https://", "www.")):
        url = key if key.startswith("http") else f"https://{key}"
        _open_url(url)
        return f"✅ Ochildi: {url}"

    # 3. .com/.uz/.org/.net bilan kelsa
    if any(key.endswith(ext) for ext in (".com", ".uz", ".ru", ".org", ".net", ".io", ".ai")):
        url = f"https://{key}"
        _open_url(url)
        return f"✅ Ochildi: {url}"

    # 4. Google'da qidirish (noma'lum nom)
    return google_search(name)


def youtube_search(query: str) -> str:
    """YouTube'da qidirish."""
    encoded = urllib.parse.quote(query)
    url = f"https://www.youtube.com/results?search_query={encoded}"
    _open_url(url)
    return f"✅ YouTube'da qidirish: '{query}'"


def youtube_play(query: str) -> str:
    """YouTube'da birinchi videoni topib, to'g'ridan-to'g'ri qo'yib berish (Play)."""
    import json as _json
    import subprocess as _sp

    encoded = urllib.parse.quote(query)
    search_url = f"https://www.youtube.com/results?search_query={encoded}"

    try:
        # yt-dlp orqali birinchi video ID ni olish (brauzer ochmaydi, faqat qidiradi)
        result = _sp.run(
            [
                "yt-dlp",
                "--dump-json",          # faqat JSON ma'lumot, yuklamaydi
                "--no-playlist",
                "--max-downloads", "1",
                f"ytsearch1:{query}",   # YouTube'da 1 ta natija qidirish
            ],
            capture_output=True,
            text=True,
            timeout=15,
        )

        if result.returncode == 0 and result.stdout.strip():
            data = _json.loads(result.stdout.strip().splitlines()[0])
            video_id = data.get("id") or data.get("webpage_url", "").split("v=")[-1]
            video_url = f"https://www.youtube.com/watch?v={video_id}&autoplay=1"
            # Chrome autoplay flag bilan ochish, muvaffaqiyatsiz bo'lsa oddiy brauzer
            if not _open_url_chrome(video_url):
                _open_url(video_url)
            title = data.get("title", query)
            return f"✅ Qo'yildi: '{title}'"

    except FileNotFoundError:
        # yt-dlp o'rnatilmagan
        console.print("[yellow]⚠️  yt-dlp topilmadi. O'rnatish: pip install yt-dlp[/yellow]")
    except Exception as e:
        console.print(f"[yellow]⚠️  yt-dlp xato: {e}[/yellow]")

    # Fallback: qidiruv sahifasini ochish
    _open_url(search_url)
    return f"🔍 Fallback: YouTube'da '{query}' qidirildi (videoni qo'lda bosing)"


def youtube_open(query: str = "") -> str:
    """
    YouTube bosh sahifasini ochish yoki
    qidiruv so'rovi bo'lsa — qidirish.
    """
    if query.strip():
        return youtube_search(query)
    _open_url("https://youtube.com")
    return "✅ YouTube ochildi."


def google_search(query: str) -> str:
    """Google'da qidirish."""
    encoded = urllib.parse.quote(query)
    url = f"https://www.google.com/search?q={encoded}"
    _open_url(url)
    return f"✅ Google'da qidirish: '{query}'"


def yandex_search(query: str) -> str:
    """Yandex'da qidirish."""
    encoded = urllib.parse.quote(query)
    url = f"https://yandex.com/search/?text={encoded}"
    _open_url(url)
    return f"✅ Yandex'da qidirish: '{query}'"


def open_new_tab(url: str = "https://google.com") -> str:
    """Yangi tab ochish."""
    if not url.startswith("http"):
        url = f"https://{url}"
    _open_url(url)
    return f"✅ Yangi tab: {url}"


def maps_search(location: str) -> str:
    """Google Maps'da joy qidirish."""
    encoded = urllib.parse.quote(location)
    url = f"https://maps.google.com/maps?q={encoded}"
    _open_url(url)
    return f"✅ Xaritada ko'rsatildi: '{location}'"


def translate_text(text: str, to_lang: str = "uz") -> str:
    """Google Translate'da tarjima."""
    encoded = urllib.parse.quote(text)
    url = f"https://translate.google.com/?sl=auto&tl={to_lang}&text={encoded}&op=translate"
    _open_url(url)
    return f"✅ Tarjima ochildi: '{text}' → {to_lang}"