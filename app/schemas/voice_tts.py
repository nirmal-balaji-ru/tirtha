from pydantic import BaseModel, Field
from typing import Optional

class TTSRequest(BaseModel):
    text: str = Field(..., description="Text content to synthesize into speech audio")
    language_code: Optional[str] = Field("en-IN", description="BCP-47 language tag (e.g. te-IN, hi-IN, ta-IN, kn-IN, ml-IN, en-IN)")
    speaker_gender: Optional[str] = Field("female", description="Preferred voice gender: female or male")
    speech_rate: Optional[float] = Field(1.0, description="Speech rate multiplier")

class TTSResponse(BaseModel):
    success: bool = Field(True, description="Whether speech synthesis succeeded")
    audio_base64: Optional[str] = Field(None, description="Base64 data URL of the generated audio")
    audio_format: str = Field("audio/wav", description="MIME type of the audio stream")
    language_code: str = Field("en-IN", description="Applied language code")
    source: str = Field("browser_web_speech", description="TTS engine: sarvam_bulbul, pyttsx3_local, or browser_web_speech")
    message: Optional[str] = Field(None, description="Informational message or instruction for client player")
