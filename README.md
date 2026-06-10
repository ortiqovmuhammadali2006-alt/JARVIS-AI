# 🤖 JARVIS — Personal AI Assistant

Terminal'da ishlovchi shaxsiy AI yordamchi.
O'zbek va Ingliz tilida ovoz + matn buyruqlari orqali kompyuteringizni boshqaring.

```
  ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗
  ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝
  ██║███████║██████╔╝██║   ██║██║███████╗
  ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║
  ██║██║  ██║██║  ██║ ╚████╔╝ ██║███████║
  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝
```

---

## ⚡ Funksiyalar

| Buyruq (O'zbek) | Bajariladi |
|-----------------|------------|
| "Desktop'da Projects papkasi yarat" | Yangi papka yaratadi |
| "Home papkasidagi fayllarni ko'rsat" | Fayl ro'yxatini chiqaradi |
| "Chrome'ni och" | Brauzerni ishga tushiradi |
| "report.txt ni o'qi" | Fayl mazmunini ko'rsatadi |
| "CPU va RAM holatini ko'rsat" | Tizim resurslarini chiqaradi |
| "Screenshot ol" | Ekran rasmini saqlaydi |
| "Fayl nomi o'zgartir: eski.txt → yangi.txt" | Fayl nomini o'zgartiradi |
| "Notepad'ni yop" | Ilovani yopadi |

---

## 🛠️ O'rnatish

### 1. Talablar

- Python 3.11+
- Anthropic API key ([anthropic.com](https://anthropic.com))

### 2. Klonlash va sozlash

```bash
# Papkaga o'tish
cd jarvis

# Virtual muhit
python -m venv venv
source venv/bin/activate    # Linux/Mac
venv\Scripts\activate       # Windows

# Kutubxonalar
pip install -r requirements.txt
```

### 3. PyAudio o'rnatish (mikrofon uchun)

**Windows:**
```bash
pip install pyaudio
```

**Linux:**
```bash
sudo apt-get install portaudio19-dev python3-pyaudio
pip install pyaudio
```

**macOS:**
```bash
brew install portaudio
pip install pyaudio
```

### 4. .env fayl

```bash
cp .env.example .env
```

`.env` faylni oching va API key'larni kiriting:
```
ANTHROPIC_API_KEY=sk-ant-...
JARVIS_LANGUAGE=uz
JARVIS_VOICE_ENABLED=true
```

---

## 🚀 Ishga tushirish

```bash
# Ovoz + matn rejimi (asosiy)
python jarvis.py

# Faqat matn rejimi (mikrofon yo'q)
python jarvis.py --text

# Ovozli javobsiz (faqat matn output)
python jarvis.py --no-voice

# Yordam
python jarvis.py --help
```

---

## 📁 Loyiha tuzilmasi

```
jarvis/
├── jarvis.py              # 🚀 Asosiy fayl — bu yerdan ishlatiladi
├── config/
│   └── settings.py        # Barcha sozlamalar
├── core/
│   ├── brain.py           # 🧠 Claude AI — buyruqlarni parse qiladi
│   ├── executor.py        # ⚙️  Action dispatcher
│   ├── listener.py        # 🎤 Ovoz → matn (STT)
│   └── speaker.py         # 🔊 Matn → ovoz (TTS)
├── skills/
│   ├── file_manager.py    # 📁 Fayl/papka boshqaruv
│   └── system_control.py  # 💻 Ilova va tizim boshqaruv
├── logs/
│   └── jarvis.log         # Log fayl
├── .env.example           # Config namunasi
├── requirements.txt
└── README.md
```

---

## ⚙️ Konfiguratsiya

`.env` faylidagi asosiy sozlamalar:

| Sozlama | Qiymat | Ma'no |
|---------|--------|-------|
| `ANTHROPIC_API_KEY` | `sk-ant-...` | Claude API key |
| `JARVIS_LANGUAGE` | `uz` / `en` / `uz+en` | Asosiy til |
| `JARVIS_VOICE_ENABLED` | `true/false` | Ovozli javob |
| `STT_ENGINE` | `google` / `whisper` | STT engine |
| `TTS_RATE` | `175` | Nutq tezligi |

---

## 💬 Maxsus buyruqlar

| Buyruq | Ta'sir |
|--------|--------|
| `yordam` / `help` | Ko'mak menyu |
| `tarix` / `clear history` | Suhbat tarixini tozala |
| `chiqish` / `exit` / `xayr` | Jarvis'ni to'xtat |

---

## 🔧 Muammolar

**"PyAudio not found"** → Yuqoridagi PyAudio o'rnatish bo'limiga qarang.

**"STT ishlamayapti"** → `--text` flag bilan ishga tushiring, keyinroq mikrofon o'rnating.

**"TTS ovozi chiqmayapti"** → `JARVIS_VOICE_ENABLED=false` qo'ying yoki `--no-voice` flag ishlating.

**Windows'da belgisi o'girilib ko'rinsa** → Terminal'da UTF-8 kodlashni yoqing:
```
chcp 65001
```

---

## 🗺️ Roadmap (v2)

- [ ] Web qidirish (DuckDuckGo)
- [ ] Telegram xabar yuborish
- [ ] Taqvim va eslatmalar
- [ ] Faol oyna boshqaruv
- [ ] Plugin tizimi
- [ ] Wake word detection ("Hey Jarvis!")
