"""
core/voice.py — Voice Engine
Speech-to-Text (microphone → text) and Text-to-Speech (text → audio).
Falls back gracefully if audio libraries aren't installed.
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import (
    TTS_RATE, TTS_VOLUME, TTS_VOICE,
    STT_LANGUAGE, STT_TIMEOUT, STT_PHRASE_LIMIT
)
from utils.logger import log

# ── Optional imports ──────────────────────────────────────
try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

try:
    import speech_recognition as sr
    STT_AVAILABLE = True
except ImportError:
    STT_AVAILABLE = False


class VoiceEngine:
    """Handles all audio I/O for Jarvis."""

    def __init__(self):
        self._init_tts()
        self._init_stt()

    # ── TTS ───────────────────────────────────────────────

    def _init_tts(self):
        if not TTS_AVAILABLE:
            log("pyttsx3 not available — TTS disabled (print only).")
            self.tts = None
            return
        try:
            self.tts = pyttsx3.init()
            self.tts.setProperty("rate",   TTS_RATE)
            self.tts.setProperty("volume", TTS_VOLUME)

            # Try to set preferred gender voice
            voices = self.tts.getProperty("voices")
            for voice in voices:
                if TTS_VOICE.lower() in voice.name.lower():
                    self.tts.setProperty("voice", voice.id)
                    break

            log("TTS engine initialized.")
        except Exception as e:
            log(f"TTS init failed: {e}")
            self.tts = None

    def speak(self, text: str):
        """Speak text aloud (or just log if TTS unavailable)."""
        log(f"Speaking: {text}")
        if self.tts:
            try:
                self.tts.say(text)
                self.tts.runAndWait()
            except Exception as e:
                log(f"TTS speak error: {e}")
        # Always print regardless (useful in text mode)

    # ── STT ───────────────────────────────────────────────

    def _init_stt(self):
        if not STT_AVAILABLE:
            log("SpeechRecognition not available — STT disabled.")
            self.recognizer = None
            return
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold        = 300
        self.recognizer.dynamic_energy_threshold = True
        log("STT engine initialized.")

    def listen(self) -> str | None:
        """
        Listen from microphone and return recognised text.
        Returns None if nothing was heard or an error occurred.
        Falls back to input() if STT is unavailable.
        """
        if not STT_AVAILABLE or not self.recognizer:
            # Terminal fallback
            return input("🎤 You (type) › ").strip() or None

        try:
            with sr.Microphone() as source:
                print("🎙️  Listening…", end="\r")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(
                    source,
                    timeout=STT_TIMEOUT,
                    phrase_time_limit=STT_PHRASE_LIMIT,
                )

            print("🔄 Processing…", end="\r")
            text = self.recognizer.recognize_google(audio, language=STT_LANGUAGE)
            print(f"👤 Heard: {text}          ")
            return text

        except sr.WaitTimeoutError:
            print("⏱️  No speech detected.   ", end="\r")
            return None
        except sr.UnknownValueError:
            print("❓ Could not understand.  ", end="\r")
            return None
        except sr.RequestError as e:
            log(f"STT API error: {e}")
            return None
        except Exception as e:
            log(f"Unexpected STT error: {e}")
            return None
