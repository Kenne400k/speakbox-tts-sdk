"""Official Python SDK for SpeakBox Audio AI API (https://speakbox.io/api-docs)."""

from .client import SpeakBoxAPIError, SpeakBoxClient

__all__ = ["SpeakBoxClient", "SpeakBoxAPIError"]
__version__ = "0.1.0"
