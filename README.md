# SpeakBox TTS & Voice AI SDK (`speakbox-tts`)

Official Python & Node.js SDK + examples for the **[SpeakBox](https://speakbox.io/)** REST API (`https://api.speakbox.io`): Vietnamese & multilingual **Text-to-Speech (TTS)**, **10-second Instant Voice Cloning**, **Word-Level `.srt` Subtitles**, **Whisper GPU Speech-to-Text (STT)**, and **AI Video Dubbing**.

> **API Docs & Live Playground:** https://speakbox.io/api-docs  
> **Web Studio:** https://speakbox.io/ai/speakbox/text_to_speech  
> **Free SRT Subtitle Editor:** https://speakbox.io/cong-cu/chinh-sua-phu-de-srt  
> **Script Duration & Credits Calculator:** https://speakbox.io/cong-cu/tinh-thoi-luong-doc-kich-ban

---

## Features / Tính năng chính

- **20,000+ Voices across 22+ Languages:** Supports SpeakBox Neural (`provider: "kingcong"`, models `vieten_speech`, `lingual_speech_v2`, `jeck_speech`), `elevenlabs` (`eleven_v3`, `eleven_multilingual_v2`, `eleven_flash_v2_5`, `turbo_v2_5`), `minimax` (`speech-2.8-hd`, `speech-2.8-turbo`, `speech-02-hd`, `speech-02-turbo`), `edge_tts`, and `kokoro`.
- **Word-Level `.srt` Subtitles:** Set `export_srt: true` to receive a downloadable `.srt` file synchronized for CapCut & Premiere Pro.
- **Instant Voice Cloning:** Clone custom voices from 10–30 second reference audio (`POST /v1/voices/clone`).
- **Speech-to-Text & Video Dubbing:** Transcribe audio (`POST /v1/speech-to-text`) and translate/dub videos (`POST /v1/dubbing`).
- **Compatible Auth Headers:** Accepts `xi-api-key`, `Authorization: Bearer`, or `X-API-Key`.
- **Automatic Refund Policy:** Failed API tasks trigger an automatic 100% Credit refund.

---

## Quickstart — Python (`>= 3.9`)

```bash
cd python
pip install -e .
export SPEAKBOX_API_KEY="your_api_key_here"
python examples/tts_with_srt.py
```

```python
import os
from speakbox_tts import SpeakBoxClient

client = SpeakBoxClient(api_key=os.environ["SPEAKBOX_API_KEY"])

result = client.synthesize_and_wait(
    voice_id="BGC20Gf5f36lf17lw2Y1N",
    text="Chào mừng bạn đến với SpeakBox API. Đây là giọng đọc AI tiếng Việt kèm phụ đề SRT chuẩn xác.",
    provider="kingcong",
    model_id="vieten_speech",
    speed=1.0,
    export_srt=True,
)

print("Audio URL:", result.get("audio_url"))
print("SRT URL:", result.get("srt_url"))
```

---

## Quickstart — Node.js (`>= 18`, Zero Dependencies)

```bash
cd node
export SPEAKBOX_API_KEY="your_api_key_here"
node examples/tts-with-srt.mjs
```

```js
import { SpeakBoxClient } from "./src/index.js";

const client = new SpeakBoxClient({ apiKey: process.env.SPEAKBOX_API_KEY });

const result = await client.synthesizeAndWait({
  voiceId: "BGC20Gf5f36lf17lw2Y1N",
  text: "Chào mừng bạn đến với SpeakBox API. Đây là giọng đọc AI tiếng Việt kèm phụ đề SRT chuẩn xác.",
  provider: "kingcong",
  modelId: "vieten_speech",
  speed: 1.0,
  exportSrt: true,
});

console.log("Audio URL:", result.audio_url);
console.log("SRT URL:", result.srt_url);
```

---

## Endpoints Reference

| Feature | Method & Path | Description |
|---|---|---|
| Health Check | `GET /v1/health-check` | Verify API gateway & key validity |
| Credits Balance | `GET /v1/credits` | Check remaining account credits |
| Providers & Models | `GET /v1/providers`, `GET /v1/models` | List available engines & models |
| Voice Library | `GET /v1/voices` | Search voices (`provider`, `language`, `gender`, `search`) |
| Text to Speech | `POST /v1/text-to-speech/{voice_id}` | Create TTS job (`export_srt` optional) |
| Voice Cloning | `POST /v1/voices/clone`, `GET /v1/voices/cloned` | Clone from audio file or URL |
| Speech to Text | `POST /v1/speech-to-text` | Transcribe to JSON or `.srt` |
| AI Video Dubbing | `POST /v1/dubbing` | Dub video between languages |
| Task Status & History | `GET /v1/task/{task_id}`, `GET /v1/tasks` | Poll status until `done` |

---

## Credit Base Rates & Add-on Multipliers

Formula: `Credits = Characters × Base Rate × Add-on Multipliers`

| Provider | Model ID | Rate (Credits / Char) |
|---|---|---:|
| Edge TTS / Kokoro | All models | `0.50` |
| ElevenLabs | `eleven_flash_v2_5` / `turbo_v2_5` | `0.56` |
| MiniMax | `speech-2.8-turbo` / `speech-02-turbo` | `0.672` |
| ElevenLabs | `eleven_v3` / `eleven_multilingual_v2` | `1.12` |
| MiniMax | `speech-2.8-hd` / `speech-02-hd` | `1.12` |
| SpeakBox Neural (`kingcong`) | `vieten_speech` / `lingual_speech_v2` | `1.12` |
| SpeakBox Cinema (`kingcong`) | `jeck_speech` | `2.24` |

- **Standard Library Voice:** `×1.00`
- **Cloned Voice (MiniMax / SpeakBox):** `×1.15` (`+15%`)
- **Word-level SRT Subtitles (`export_srt: true`):** `×1.15` (`+15%`)
- **Cloned Voice + SRT Subtitles:** `×1.3225` (`1.15 × 1.15`)

---

## Links

- Website: https://speakbox.io/
- API Reference: https://speakbox.io/api-docs
- Blog & Guides: https://speakbox.io/blog
- Free Creator Tools: https://speakbox.io/cong-cu
- License: MIT
