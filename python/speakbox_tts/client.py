"""Typed HTTP client for the SpeakBox Audio AI REST API."""

from __future__ import annotations

import os
import time
from typing import Any, Dict, Optional

import requests


class SpeakBoxAPIError(RuntimeError):
    """Raised when the SpeakBox API returns an HTTP or task failure."""

    def __init__(self, message: str, status_code: Optional[int] = None, payload: Any = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload


class SpeakBoxClient:
    """Client wrapper for https://api.speakbox.io/v1 endpoints."""

    DEFAULT_BASE_URL = "https://api.speakbox.io"

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 60.0,
    ) -> None:
        resolved_key = api_key or os.environ.get("SPEAKBOX_API_KEY", "")
        if not resolved_key:
            raise ValueError("Missing api_key (pass api_key=... or set SPEAKBOX_API_KEY).")
        self.api_key = resolved_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"xi-api-key": self.api_key})

    def _request(self, method: str, path: str, **kwargs: Any) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        kwargs.setdefault("timeout", self.timeout)
        response = self.session.request(method, url, **kwargs)
        try:
            data = response.json()
        except ValueError as exc:
            raise SpeakBoxAPIError(
                f"Non-JSON response ({response.status_code}): {response.text[:300]}",
                status_code=response.status_code,
            ) from exc

        if response.status_code >= 400:
            msg = data.get("message") or data.get("error") or f"HTTP {response.status_code}"
            raise SpeakBoxAPIError(str(msg), status_code=response.status_code, payload=data)
        return data

    def health_check(self) -> Dict[str, Any]:
        """Verify API gateway availability and key validity."""
        return self._request("GET", "/v1/health-check")

    def get_credits(self) -> Dict[str, Any]:
        """Return the account credit balance and registered email."""
        return self._request("GET", "/v1/credits")

    def list_providers(self) -> Dict[str, Any]:
        """List active speech providers."""
        return self._request("GET", "/v1/providers")

    def list_models(self, provider: Optional[str] = None) -> Dict[str, Any]:
        """List supported speech models, optionally filtered by provider."""
        params = {"provider": provider} if provider else None
        return self._request("GET", "/v1/models", params=params)

    def list_voices(
        self,
        provider: Optional[str] = None,
        language: Optional[str] = None,
        gender: Optional[str] = None,
        search: Optional[str] = None,
        page: int = 1,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """Search paginated voices across providers and languages."""
        params: Dict[str, Any] = {"page": page, "limit": limit}
        if provider:
            params["provider"] = provider
        if language:
            params["language"] = language
        if gender:
            params["gender"] = gender
        if search:
            params["search"] = search
        return self._request("GET", "/v1/voices", params=params)

    def create_tts(
        self,
        voice_id: str,
        text: str,
        provider: str = "kingcong",
        model_id: str = "vieten_speech",
        speed: float = 1.0,
        pitch: float = 1.0,
        vol: float = 1.0,
        export_srt: bool = True,
    ) -> Dict[str, Any]:
        """Submit a Text-to-Speech job and return task metadata."""
        payload = {
            "text": text,
            "provider": provider,
            "model_id": model_id,
            "speed": speed,
            "pitch": pitch,
            "vol": vol,
            "export_srt": export_srt,
        }
        return self._request("POST", f"/v1/text-to-speech/{voice_id}", json=payload)

    def get_task(self, task_id: str) -> Dict[str, Any]:
        """Poll a single synthesis or dubbing task by ID."""
        return self._request("GET", f"/v1/task/{task_id}")

    def list_tasks(self, page: int = 1, limit: int = 20) -> Dict[str, Any]:
        """Fetch paginated task history."""
        return self._request("GET", "/v1/tasks", params={"page": page, "limit": limit})

    def wait_for_task(
        self,
        task_id: str,
        poll_interval: float = 1.5,
        timeout: float = 180.0,
    ) -> Dict[str, Any]:
        """Poll task status until it reaches done/completed or raises on failure/timeout."""
        deadline = time.monotonic() + timeout
        while True:
            result = self.get_task(task_id)
            status = str(result.get("task_status") or result.get("status") or "").lower()
            if status in ("done", "completed"):
                return result
            if status in ("failed", "error"):
                raise SpeakBoxAPIError(
                    str(result.get("error") or result.get("message") or "Task failed"),
                    payload=result,
                )
            if time.monotonic() >= deadline:
                raise TimeoutError(f"Timed out waiting for task {task_id} after {timeout}s")
            time.sleep(poll_interval)

    def synthesize_and_wait(
        self,
        voice_id: str,
        text: str,
        provider: str = "kingcong",
        model_id: str = "vieten_speech",
        speed: float = 1.0,
        pitch: float = 1.0,
        vol: float = 1.0,
        export_srt: bool = True,
        poll_interval: float = 1.5,
        timeout: float = 180.0,
    ) -> Dict[str, Any]:
        """Create a TTS job and block until audio_url (and optional srt_url) is ready."""
        submitted = self.create_tts(
            voice_id=voice_id,
            text=text,
            provider=provider,
            model_id=model_id,
            speed=speed,
            pitch=pitch,
            vol=vol,
            export_srt=export_srt,
        )
        task_id = submitted.get("task_id")
        if not task_id:
            return submitted
        return self.wait_for_task(str(task_id), poll_interval=poll_interval, timeout=timeout)

    def download_file(self, url: str, dest_path: str) -> str:
        """Download an output audio or SRT file URL to a local path."""
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        with open(dest_path, "wb") as handle:
            handle.write(response.content)
        return dest_path

    def clone_voice(
        self,
        name: str,
        file_path: Optional[str] = None,
        audio_url: Optional[str] = None,
        provider: str = "kingcong",
        description: str = "",
    ) -> Dict[str, Any]:
        """Clone a custom voice from a 10-30s audio sample file or public URL."""
        if not file_path and not audio_url:
            raise ValueError("Provide either file_path or audio_url.")
        form_data: Dict[str, str] = {"name": name, "provider": provider}
        if description:
            form_data["description"] = description
        if audio_url:
            form_data["audio_url"] = audio_url
            return self._request("POST", "/v1/voices/clone", data=form_data)

        assert file_path is not None
        with open(file_path, "rb") as audio_file:
            files = {"file": (os.path.basename(file_path), audio_file)}
            return self._request("POST", "/v1/voices/clone", data=form_data, files=files)

    def list_cloned_voices(self) -> Dict[str, Any]:
        """Retrieve private cloned voices created under the account."""
        return self._request("GET", "/v1/voices/cloned")

    def speech_to_text(
        self,
        file_path: Optional[str] = None,
        audio_url: Optional[str] = None,
        language: str = "vi",
        response_format: str = "json",
    ) -> Dict[str, Any]:
        """Transcribe audio using Whisper GPU / Groq LPU into JSON or SRT."""
        if not file_path and not audio_url:
            raise ValueError("Provide either file_path or audio_url.")
        form_data = {"language": language, "response_format": response_format}
        if audio_url:
            form_data["audio_url"] = audio_url
            return self._request("POST", "/v1/speech-to-text", data=form_data)

        assert file_path is not None
        with open(file_path, "rb") as audio_file:
            files = {"file": (os.path.basename(file_path), audio_file)}
            return self._request("POST", "/v1/speech-to-text", data=form_data, files=files)

    def create_dubbing(
        self,
        video_url: str,
        source_lang: str = "en",
        target_lang: str = "vi",
        voice_clone: bool = True,
    ) -> Dict[str, Any]:
        """Submit an AI video dubbing job."""
        payload = {
            "video_url": video_url,
            "source_lang": source_lang,
            "target_lang": target_lang,
            "voice_clone": voice_clone,
        }
        return self._request("POST", "/v1/dubbing", json=payload)
