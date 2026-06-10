import httpx

api_key = "AIzaSyBG9QnZ1ATsZIDmoMR0ijvteRzuZOwJu14"

models = [
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemini-2.5-flash-lite",
    "gemini-flash-latest",
    "gemini-flash-lite-latest",
    "gemini-3.1-flash-lite"
]

print("Google Gemini modellarini test qilish boshlandi...\n")

for model in models:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = {
        "contents": [{"role": "user", "parts": [{"text": "Say OK"}]}]
    }
    try:
        response = httpx.post(url, json=payload, timeout=10.0)
        if response.status_code == 200:
            print(f"[OK] {model} - SUCCESS (200 OK)!")
            print(f"Javob: {response.json()['candidates'][0]['content']['parts'][0]['text'].strip()}\n")
        else:
            # Clean response text of unicode characters
            err_msg = response.text.encode('ascii', errors='ignore').decode('ascii')
            print(f"[ERROR] {model} - Status ({response.status_code}): {err_msg[:200]}")
    except Exception as e:
        print(f"[ERROR] {model} - Exception: {e}")
