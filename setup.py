"""
setup.py — Jarvis o'rnatish
"""
from setuptools import setup, find_packages

setup(
    name="jarvis-ai",
    version="1.0.0",
    description="JARVIS — Personal AI Assistant (Terminal)",
    packages=find_packages(),
    python_requires=">=3.11",
    install_requires=[
        "anthropic>=0.26.0",
        "openai>=1.30.0",
        "SpeechRecognition>=3.10.0",
        "pyttsx3>=2.90",
        "pyaudio>=0.2.14",
        "psutil>=5.9.0",
        "pyautogui>=0.9.54",
        "python-dotenv>=1.0.0",
        "rich>=13.7.0",
        "pydantic>=2.7.0",
        "pydantic-settings>=2.2.0",
    ],
    entry_points={
        "console_scripts": [
            "jarvis=jarvis:main",
        ]
    },
)
