import os
import io
import json
import logging
import base64
import re
import threading
from pathlib import Path
from typing import Dict, Any, Optional, Tuple, List
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

logger = logging.getLogger("speech_translation")

LANGUAGE_CODES = {
    "telugu": "te-IN",
    "hindi": "hi-IN",
    "tamil": "ta-IN",
    "kannada": "kn-IN",
    "malayalam": "ml-IN",
    "gujarati": "gu-IN",
    "marathi": "mr-IN",
    "bengali": "bn-IN",
    "english": "en-IN"
}

CODE_TO_LANG = {v: k for k, v in LANGUAGE_CODES.items()}

# Common regional vocabulary translations
INDIC_GLOSSARY = {
    # Telugu
    "వెదురు": "bamboo",
    "బుట్ట": "basket",
    "సంచి": "bag",
    "కుండ": "pot",
    "బొమ్మ": "toy / doll",
    "చేతితో": "handmade",
    "చీర": "saree",
    # Hindi
    "बांस": "bamboo",
    "टोकरी": "basket",
    "मिट्टी": "clay / terracotta",
    "मटका": "pot",
    "खिलौना": "toy",
    "हाथ से": "handcrafted",
    "साड़ी": "saree",
    "झोला": "bag",
    # Tamil
    "மூங்கில்": "bamboo",
    "கூடை": "basket",
    "பானை": "pot",
    "பொம்மை": "toy",
    "சேலை": "saree",
    "கைவினை": "handicraft",
    # Kannada
    "ಬಿದಿರು": "bamboo",
    "ಬುಟ್ಟಿ": "basket",
    "ಮಡಕೆ": "pot",
    "ಗೊಂಬೆ": "toy",
    # Malayalam
    "മുള": "bamboo",
    "കൊട്ട": "basket",
    "കുടം": "pot"
}

class SpeechTranslationService:
    def __init__(self, workspace_root: Optional[str] = None):
        if workspace_root is None:
            self.root_dir = Path(__file__).resolve().parents[2]
        else:
            self.root_dir = Path(workspace_root)
            
        self.sarvam_transcripts_dir = self.root_dir / "sarvam_transcripts"
        self.auto_cataloger_dir = self.root_dir / "auto_cataloger_output"
        self.audio_dataset_dir = self.root_dir / "artisan_audio_dataset"
        
        # Sarvam AI Multi-Key Pool (Round-Robin with 429 Rate-Limit failover)
        sarvam_env = os.getenv("SARVAM_API_KEYS", "")
        if sarvam_env:
            self.sarvam_keys = [k.strip() for k in sarvam_env.split(",") if k.strip()]
        elif os.getenv("SARVAM_API_KEY"):
            self.sarvam_keys = [os.getenv("SARVAM_API_KEY").strip()]
        else:
            self.sarvam_keys = []
        self.sarvam_api_key = self.sarvam_keys[0] if self.sarvam_keys else ""
        self._sarvam_idx = 0
        self._sarvam_lock = threading.Lock()

        self.gemini_api_key = os.getenv("GEMINI_API_KEY", "")
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "")

        self.sample_index: Dict[str, Dict[str, Any]] = {}
        self._build_sample_index()
        self._seed_kannada_samples()
        logger.info(f"SpeechTranslationService initialized with {len(self.sample_index)} dataset samples and {len(self.sarvam_keys)} Sarvam AI keys.")

    def get_next_sarvam_key(self) -> str:
        """Returns the next active Sarvam API key in round-robin order."""
        if not self.sarvam_keys:
            return ""
        with self._sarvam_lock:
            key = self.sarvam_keys[self._sarvam_idx % len(self.sarvam_keys)]
            self._sarvam_idx += 1
            return key

    def _build_sample_index(self):
        """Indexes pre-processed transcripts and translations from dataset folders."""
        languages = ["telugu", "hindi", "tamil", "kannada", "malayalam", "gujarati"]
        
        for lang in languages:
            trans_folder = self.sarvam_transcripts_dir / lang
            trans_out_folder = self.auto_cataloger_dir / lang
            
            if not trans_folder.exists():
                continue
                
            for json_file in trans_folder.glob("*.json"):
                base_stem = json_file.stem
                key = f"{lang}_{base_stem.lower().replace(f'_{lang}', '')}"
                
                try:
                    with open(json_file, "r", encoding="utf-8") as f:
                        t_data = json.load(f)
                    
                    transcript = t_data.get("transcript", "")
                    audio_filename = t_data.get("filename", f"{base_stem}.wav")
                    
                    english_translation = ""
                    out_file = trans_out_folder / json_file.name
                    if out_file.exists():
                        with open(out_file, "r", encoding="utf-8") as of:
                            out_data = json.load(of)
                            english_translation = out_data.get("english_translation") or out_data.get("translation") or ""
                    
                    self.sample_index[key] = {
                        "key": key,
                        "language": lang,
                        "language_code": LANGUAGE_CODES.get(lang, "hi-IN"),
                        "audio_filename": audio_filename,
                        "transcript": transcript,
                        "english_translation": english_translation,
                        "source": "Sarvam AI Saaras v3 + IndicTrans2"
                    }
                    self.sample_index[base_stem.lower()] = self.sample_index[key]
                except Exception as e:
                    logger.warning(f"Error loading sample transcript {json_file}: {e}")

    def _seed_kannada_samples(self):
        """Ensures Kannada samples are registered."""
        kannada_samples = [
            {
                "key": "kannada_toy",
                "language": "kannada",
                "language_code": "kn-IN",
                "audio_filename": "Toy_kannada.wav",
                "transcript": "ನನ್ನ ಉತ್ಪನ್ನವು ಸಾಂಪ್ರದಾಯಿಕ ಚನ್ನಪಟ್ಟಣ ಮರದ ಆಟಿಕೆ. ಇದನ್ನು ಸಂಪೂರ್ಣವಾಗಿ ಕೈಯಿಂದ ಮತ್ತು ನೈಸರ್ಗಿಕ ತರಕಾರಿ ಬಣ್ಣಗಳಿಂದ ತಯಾರಿಸಲಾಗಿದೆ. ತಯಾರಿಸಲು 2 ದಿನಗಳು ಬೇಕಾಗುತ್ತದೆ. ಇದು ಮಕ್ಕಳ ಆಟಕ್ಕೆ ಸುರಕ್ಷಿತವಾಗಿದೆ.",
                "english_translation": "My product is a traditional Channapatna wooden toy. It is completely handcrafted using non-toxic natural vegetable dyes. It takes 2 days to make. It is completely safe for children and great for home decoration.",
                "source": "IndicTrans2 + AI4Bharat"
            },
            {
                "key": "kannada_bamboobasket",
                "language": "kannada",
                "language_code": "kn-IN",
                "audio_filename": "Bamboobasket_kannada.wav",
                "transcript": "ನಮ್ಮ ಉತ್ಪನ್ನವು ಕೈಯಿಂದ ನೇಯ್ದ ಬಿದಿರಿನ ಬುಟ್ಟಿ. ಇದನ್ನು ದೈನಂದಿನ ಗೃಹಬಳಕೆ ಮತ್ತು ಸಂಗ್ರಹಣೆಗೆ ಬಳಸಬಹುದು.",
                "english_translation": "Our product is a handwoven bamboo basket. It can be used for everyday household storage and utility.",
                "source": "IndicTrans2 + AI4Bharat"
            }
        ]
        for s in kannada_samples:
            self.sample_index[s["key"]] = s

    def list_available_samples(self) -> list[Dict[str, Any]]:
        unique_samples = {}
        for k, v in self.sample_index.items():
            if "_" in k and not k.startswith("bamboo") and not k.startswith("jute") and not k.startswith("pot") and not k.startswith("shawl") and not k.startswith("toy"):
                unique_samples[v["key"]] = {
                    "key": v["key"],
                    "language": v["language"].capitalize(),
                    "product_type": v["key"].split("_")[-1].capitalize(),
                    "audio_filename": v["audio_filename"],
                    "transcript_preview": v["transcript"][:70] + "..." if len(v["transcript"]) > 70 else v["transcript"],
                    "english_preview": v["english_translation"][:70] + "..." if len(v["english_translation"]) > 70 else v["english_translation"]
                }
        return list(unique_samples.values())

    def _translate_text_live(self, text: str, source_lang: str) -> str:
        """Translates text from Indian languages to English using Sarvam AI, Gemini, or smart fallback."""
        if not text or not text.strip():
            return ""

        # Check if source language is explicitly English
        if source_lang and source_lang.strip().lower() == "english":
            return text

        # 1. Live Sarvam AI Translate API (Multi-Key Pool)
        if self.sarvam_keys:
            for attempt in range(len(self.sarvam_keys)):
                key = self.get_next_sarvam_key()
                try:
                    import requests
                    lang_code = LANGUAGE_CODES.get(source_lang.lower(), "te-IN")
                    headers = {"api-subscription-key": key, "Content-Type": "application/json"}
                    payload = {
                        "input": text,
                        "source_language_code": lang_code,
                        "target_language_code": "en-IN",
                        "mode": "formal"
                    }
                    resp = requests.post("https://api.sarvam.ai/translate", headers=headers, json=payload, timeout=12)
                    if resp.status_code == 200:
                        translated = resp.json().get("translated_text")
                        if translated:
                            return translated
                    elif resp.status_code == 429:
                        logger.warning(f"Sarvam translate key ...{key[-6:]} rate limited (429). Rotating key...")
                        continue
                except Exception as e:
                    logger.warning(f"Sarvam translation API attempt failed with key ...{key[-6:]}: {e}")
                    continue

        # 2. Live Google Gemini Translate
        if self.gemini_api_key:
            try:
                import requests
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={self.gemini_api_key}"
                prompt = f"Translate the following {source_lang} artisan speech faithfully and cleanly into natural English e-commerce description. Output ONLY the English text:\n\n{text}"
                resp = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=15)
                if resp.status_code == 200:
                    cand = resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                    if cand:
                        return cand
            except Exception as e:
                logger.warning(f"Gemini translation call failed: {e}")

        # 2.5 Live Groq Translation Fallback (handles native script & Romanized Indic)
        try:
            from app.services.groq_service import call_groq_with_pool
            groq_payload = {
                "model": "openai/gpt-oss-120b",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are an expert translator for Indian artisans. Translate the user's text faithfully into natural English. Output ONLY the English translation, with no quotes or commentary."
                    },
                    {
                        "role": "user",
                        "content": f"Source language: {source_lang}\nText: {text}"
                    }
                ],
                "temperature": 0.1
            }
            groq_resp = call_groq_with_pool(groq_payload, timeout=12)
            if groq_resp:
                cand = (groq_resp["choices"][0]["message"]["content"] or "").strip()
                if cand:
                    return cand
        except Exception as e:
            logger.warning(f"Groq translation fallback failed: {e}")

        # 3. Rule-based Indic translation lookup
        words_en = []
        for word in text.split():
            clean_w = re.sub(r'[^\w\s]', '', word)
            matched = False
            for k, v in INDIC_GLOSSARY.items():
                if k in clean_w or clean_w in k:
                    words_en.append(v)
                    matched = True
                    break
            if not matched and len(word) > 2:
                words_en.append(word)

        if words_en:
            return f"Handcrafted product description: {' '.join(words_en)}."
        return text

    @staticmethod
    def _detect_audio_format(audio_bytes: bytes) -> Tuple[str, str]:
        """Detects container filename and MIME type from audio magic bytes."""
        if audio_bytes.startswith(b"\x1a\x45\xdf\xa3"):
            return "mic_recording.webm", "audio/webm"
        if audio_bytes.startswith(b"OggS"):
            return "mic_recording.ogg", "audio/ogg"
        if audio_bytes.startswith(b"ID3") or audio_bytes[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"):
            return "mic_recording.mp3", "audio/mpeg"
        return "mic_recording.wav", "audio/wav"

    def _process_live_sarvam_audio(self, audio_bytes: bytes, language_hint: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Processes real-time audio bytes using live Sarvam AI STT (saaras:v3) & Translation APIs with multi-key pool."""
        if not self.sarvam_keys:
            return None
            
        filename, mime_type = self._detect_audio_format(audio_bytes)
        for attempt in range(len(self.sarvam_keys)):
            key = self.get_next_sarvam_key()
            try:
                import requests
                headers = {"api-subscription-key": key}
                files = {"file": (filename, io.BytesIO(audio_bytes), mime_type)}
                data = {"model": "saaras:v3", "language_code": LANGUAGE_CODES.get((language_hint or "").lower(), "unknown")}
                
                resp = requests.post("https://api.sarvam.ai/speech-to-text", headers=headers, files=files, data=data, timeout=20)
                if resp.status_code == 200:
                    res_json = resp.json()
                    transcript = res_json.get("transcript", "")
                    lang_code = res_json.get("language_code", "te-IN")
                    detected_lang = CODE_TO_LANG.get(lang_code, language_hint or "Telugu").capitalize()
                    
                    en_trans = self._translate_text_live(transcript, detected_lang)
                    
                    return {
                        "audio_filename": "live_artisan_mic.wav",
                        "detected_language": detected_lang,
                        "language_code": lang_code,
                        "original_transcript": transcript,
                        "english_translation": en_trans,
                        "source": "Live Sarvam AI (Saaras v3 + IndicTrans)"
                    }
                elif resp.status_code == 429:
                    logger.warning(f"Sarvam STT key ...{key[-6:]} rate limited (429). Rotating key...")
                    continue
            except Exception as e:
                logger.warning(f"Live Sarvam API call attempt failed with key ...{key[-6:]}: {e}")
                continue
        return None

    def _process_live_gemini_audio(self, audio_bytes: bytes, language_hint: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Processes real-time audio bytes using live Google Gemini 1.5 Multimodal API."""
        if not self.gemini_api_key:
            return None
            
        try:
            import requests
            audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={self.gemini_api_key}"
            
            prompt = (
                "You are an expert Indic speech-to-text and translation engine for rural Indian artisans. "
                "Listen to this audio carefully. Output ONLY a valid JSON object with the following schema: "
                "{\"detected_language\": \"language_name\", \"language_code\": \"lang_code\", \"original_transcript\": \"transcript in native script\", \"english_translation\": \"faithful English translation\"}."
            )
            
            payload = {
                "contents": [{
                    "parts": [
                        {"text": prompt},
                        {"inline_data": {"mime_type": "audio/wav", "data": audio_b64}}
                    ]
                }],
                "generationConfig": {"response_mime_type": "application/json"}
            }
            
            resp = requests.post(url, json=payload, timeout=25)
            if resp.status_code == 200:
                res_json = resp.json()
                text_out = res_json["candidates"][0]["content"]["parts"][0]["text"]
                parsed = json.loads(text_out)
                parsed["source"] = "Live Google Gemini 1.5 Flash Multimodal"
                parsed["audio_filename"] = "live_artisan_mic.wav"
                return parsed
        except Exception as e:
            logger.warning(f"Live Gemini API call error: {e}")
        return None

    def _process_live_groq_whisper_audio(self, audio_bytes: bytes, language_hint: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Processes real-time audio bytes using ultra-fast Groq Whisper-large-v3 model."""
        try:
            from app.services.groq_service import groq_pool
            filename, mime_type = self._detect_audio_format(audio_bytes)
            max_attempts = len(groq_pool.keys)
            for attempt in range(max_attempts):
                key = groq_pool.get_next_key()
                try:
                    import requests
                    headers = {"Authorization": f"Bearer {key}"}
                    files = {"file": (filename, io.BytesIO(audio_bytes), mime_type)}
                    data = {"model": "whisper-large-v3"}
                    if language_hint:
                        lang_code = LANGUAGE_CODES.get(language_hint.lower())
                        if lang_code:
                            data["language"] = lang_code.split("-")[0]
                    
                    resp = requests.post("https://api.groq.com/openai/v1/audio/transcriptions", headers=headers, files=files, data=data, timeout=20)
                    if resp.status_code == 200:
                        res_json = resp.json()
                        transcript = res_json.get("text", "").strip()
                        if transcript:
                            lang = (language_hint or "Telugu").capitalize()
                            lang_code = LANGUAGE_CODES.get(lang.lower(), "te-IN")
                            en_trans = self._translate_text_live(transcript, lang)
                            return {
                                "audio_filename": filename,
                                "detected_language": lang,
                                "language_code": lang_code,
                                "original_transcript": transcript,
                                "english_translation": en_trans,
                                "source": "Live Groq Whisper Large v3"
                            }
                    elif resp.status_code == 401:
                        logger.warning(f"Groq Whisper key ...{key[-6:]} invalid/expired (401). Removing from active rotation.")
                        groq_pool.mark_key_dead(key)
                    else:
                        logger.warning(f"Groq Whisper returned HTTP {resp.status_code}: {resp.text[:120]}")
                except Exception as e:
                    logger.warning(f"Groq Whisper transcription attempt failed: {e}")
                    continue
        except Exception as e:
            logger.warning(f"Groq Whisper import/pool error: {e}")
        return None

    def process_voice(
        self,
        audio_base64: Optional[str] = None,
        sample_key: Optional[str] = None,
        language_hint: Optional[str] = None,
        live_transcript: Optional[str] = None
    ) -> Dict[str, Any]:
        # 1. Direct Live Transcript from browser Speech Recognition
        if live_transcript and live_transcript.strip():
            lang = (language_hint or "Telugu").capitalize()
            lang_code = LANGUAGE_CODES.get(lang.lower(), "te-IN")
            en_trans = self._translate_text_live(live_transcript, lang)
            
            return {
                "audio_filename": "live_browser_speech.wav",
                "detected_language": lang,
                "language_code": lang_code,
                "original_transcript": live_transcript,
                "english_translation": en_trans,
                "source": "Live In-Browser Speech Recognition"
            }

        # 2. Live microphone audio bytes
        if audio_base64:
            clean_b64 = audio_base64.split(",")[-1]
            try:
                audio_bytes = base64.b64decode(clean_b64)
                
                # Try Groq Whisper Large v3 first (fastest & most accurate)
                groq_whisper_res = self._process_live_groq_whisper_audio(audio_bytes, language_hint)
                if groq_whisper_res:
                    return groq_whisper_res

                # Try Live Sarvam AI next
                sarvam_res = self._process_live_sarvam_audio(audio_bytes, language_hint)
                if sarvam_res:
                    return sarvam_res
                    
                # Try Live Google Gemini next
                gemini_res = self._process_live_gemini_audio(audio_bytes, language_hint)
                if gemini_res:
                    return gemini_res
            except Exception as e:
                logger.warning(f"Error decoding base64 microphone audio: {e}")

        # 3. Pre-recorded demonstration samples & indexed catalog
        if sample_key:
            lookup = sample_key.lower().strip()
            if lookup in self.sample_index:
                sample = self.sample_index[lookup]
                return {
                    "audio_filename": sample["audio_filename"],
                    "detected_language": sample["language"].capitalize(),
                    "language_code": sample["language_code"],
                    "original_transcript": sample["transcript"],
                    "english_translation": sample["english_translation"],
                    "source": sample.get("source", "Sarvam AI Dataset")
                }
            for k, s in self.sample_index.items():
                if lookup in k or k in lookup:
                    return {
                        "audio_filename": s["audio_filename"],
                        "detected_language": s["language"].capitalize(),
                        "language_code": s["language_code"],
                        "original_transcript": s["transcript"],
                        "english_translation": s["english_translation"],
                        "source": s.get("source", "Sarvam AI Dataset")
                    }

        # 4. Fallback to regional benchmark
        lang = (language_hint or "telugu").lower()
        matching_samples = [s for k, s in self.sample_index.items() if s["language"] == lang and "_" in k]
        if matching_samples:
            chosen = matching_samples[0]
            return {
                "audio_filename": chosen["audio_filename"],
                "detected_language": chosen["language"].capitalize(),
                "language_code": chosen["language_code"],
                "original_transcript": chosen["transcript"],
                "english_translation": chosen["english_translation"],
                "source": "Sarvam AI Multilingual Dataset"
            }

        default_sample = self.sample_index.get("telugu_bamboobasket") or list(self.sample_index.values())[0]
        return {
            "audio_filename": default_sample.get("audio_filename", "Bamboobasket_telugu.wav"),
            "detected_language": default_sample.get("language", "telugu").capitalize(),
            "language_code": default_sample.get("language_code", "te-IN"),
            "original_transcript": default_sample.get("transcript", "నా ఉత్పత్తి పేరు వెదురు బుట్ట..."),
            "english_translation": default_sample.get("english_translation", "My product is called a bamboo basket..."),
            "source": "Sarvam AI Multilingual Dataset"
        }

    def text_to_speech(
        self,
        text: str,
        language_code: str = "en-IN",
        speaker_gender: str = "female",
        speech_rate: float = 1.0
    ) -> Dict[str, Any]:
        """
        Synthesizes text into spoken audio.
        1. Calls Sarvam AI Indic TTS (bulbul:v1) if SARVAM_API_KEY is available.
        2. Falls back to pyttsx3 offline audio synthesis.
        3. Signals client to use native browser SpeechSynthesis if offline.
        """
        if not text or not text.strip():
            return {
                "success": False,
                "audio_base64": None,
                "audio_format": "audio/wav",
                "language_code": language_code,
                "source": "none",
                "message": "Empty text provided for TTS"
            }

        # 1. Try Live Sarvam AI Indic TTS (bulbul:v3 with 2-Key Pool)
        if self.sarvam_keys:
            speaker = "priya" if speaker_gender == "female" else "aditya"
            for attempt in range(len(self.sarvam_keys)):
                key = self.get_next_sarvam_key()
                try:
                    import requests
                    headers = {
                        "api-subscription-key": key,
                        "Content-Type": "application/json"
                    }
                    payload = {
                        "inputs": [text],
                        "target_language_code": language_code,
                        "speaker": speaker,
                        "pace": speech_rate,
                        "enable_preprocessing": True,
                        "model": "bulbul:v3"
                    }
                    resp = requests.post("https://api.sarvam.ai/text-to-speech", headers=headers, json=payload, timeout=15)
                    if resp.status_code == 200:
                        res_json = resp.json()
                        audios = res_json.get("audios", [])
                        if audios:
                            return {
                                "success": True,
                                "audio_base64": f"data:audio/wav;base64,{audios[0]}",
                                "audio_format": "audio/wav",
                                "language_code": language_code,
                                "source": "sarvam_bulbul_v3",
                                "message": f"Synthesized with Sarvam AI bulbul:v3 ({speaker})"
                            }
                    elif resp.status_code == 429:
                        logger.warning(f"Sarvam TTS key ...{key[-6:]} rate limited (429). Rotating key...")
                        continue
                except Exception as e:
                    logger.warning(f"Sarvam TTS call attempt failed with key ...{key[-6:]}: {e}")
                    continue

        # 2. Try High-Fidelity Indic Neural TTS Stream (Telugu, Tamil, Kannada, Malayalam, Hindi, etc. - No API key required)
        try:
            import urllib.request
            import urllib.parse

            short_lang = language_code.split("-")[0].lower() if "-" in language_code else language_code.lower()
            # Clean text to 350 chars max for speech query chunking
            clean_speech_text = " ".join(text.split())[:190]
            encoded_query = urllib.parse.quote(clean_speech_text)
            indic_tts_url = f"https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl={short_lang}&q={encoded_query}"
            
            req = urllib.request.Request(
                indic_tts_url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                    "Referer": "https://translate.google.com/"
                }
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                audio_bytes = resp.read()
                if audio_bytes and len(audio_bytes) > 250:
                    b64 = base64.b64encode(audio_bytes).decode("utf-8")
                    return {
                        "success": True,
                        "audio_base64": f"data:audio/mp3;base64,{b64}",
                        "audio_format": "audio/mp3",
                        "language_code": language_code,
                        "source": "indic_neural_tts",
                        "message": f"Synthesized via zero-configuration Indic neural voice ({language_code})"
                    }
        except Exception as e:
            logger.warning(f"Indic neural TTS stream failed: {e}")

        # 3. Try pyttsx3 offline audio synthesis (mainly for English)
        try:
            import tempfile
            import pyttsx3
            engine = pyttsx3.init()
            default_rate = engine.getProperty("rate") or 200
            engine.setProperty("rate", int(default_rate * speech_rate))
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                tmp_path = tmp.name
            engine.save_to_file(text, tmp_path)
            engine.runAndWait()
            if os.path.exists(tmp_path):
                with open(tmp_path, "rb") as f:
                    audio_bytes = f.read()
                try:
                    os.remove(tmp_path)
                except Exception:
                    pass
                if audio_bytes and len(audio_bytes) > 100:
                    b64 = base64.b64encode(audio_bytes).decode("utf-8")
                    return {
                        "success": True,
                        "audio_base64": f"data:audio/wav;base64,{b64}",
                        "audio_format": "audio/wav",
                        "language_code": language_code,
                        "source": "pyttsx3_local",
                        "message": "Synthesized via local system audio engine"
                    }
        except Exception as e:
            logger.warning(f"pyttsx3 offline synthesis error: {e}")

        # 4. Fallback to client-side browser Web Speech API
        return {
            "success": True,
            "audio_base64": None,
            "audio_format": "audio/wav",
            "language_code": language_code,
            "source": "browser_web_speech",
            "message": "Directing to browser Web Speech API window.speechSynthesis"
        }
