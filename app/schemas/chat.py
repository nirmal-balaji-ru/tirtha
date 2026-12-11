from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class ChatMessage(BaseModel):
    role: str = Field(..., description="Role of the speaker: 'user', 'assistant', or 'system'")
    content: str = Field(..., description="Message text content")

class ChatRequest(BaseModel):
    messages: List[ChatMessage] = Field(..., description="Conversation message history")
    language: Optional[str] = Field("en", description="Target language code or name (e.g. 'en', 'hi', 'te', 'ta')")
    synthesize_speech: Optional[bool] = Field(False, description="Whether to generate audio speech via Sarvam bulbul:v3")
    context: Optional[str] = Field(None, description="Optional UI context (e.g. 'hearassist' for deaf & hard-of-hearing artisans)")

class ChatResponse(BaseModel):
    reply: str = Field(..., description="AI Business Copilot textual response")
    language: str = Field("en", description="Detected or responded language")
    suggested_actions: List[str] = Field(default_factory=list, description="Follow-up quick action prompts")
    audio_base64: Optional[str] = Field(None, description="Optional synthesized audio data URI (Sarvam bulbul:v3)")
    provider: str = Field("Groq LPU (qwen3.8-27b • 7-Key Pool)", description="Inference engine used")
