import { readFile } from "node:fs/promises";
import { basename } from "node:path";

/**
 * Error raised when SpeakBox API returns an HTTP error or failed task status.
 */
export class SpeakBoxAPIError extends Error {
  constructor(message, { statusCode = null, payload = null } = {}) {
    super(message);
    this.name = "SpeakBoxAPIError";
    this.statusCode = statusCode;
    this.payload = payload;
  }
}

/**
 * Zero-dependency ESM client for https://api.speakbox.io/v1
 */
export class SpeakBoxClient {
  static DEFAULT_BASE_URL = "https://api.speakbox.io";

  constructor({ apiKey = process.env.SPEAKBOX_API_KEY, baseUrl = SpeakBoxClient.DEFAULT_BASE_URL } = {}) {
    if (!apiKey) {
      throw new Error("Missing apiKey (pass { apiKey } or set SPEAKBOX_API_KEY).");
    }
    this.apiKey = apiKey;
    this.baseUrl = baseUrl.replace(/\/+$/, "");
  }

  async _request(method, path, { params = null, jsonBody = null, formData = null } = {}) {
    let url = `${this.baseUrl}${path}`;
    if (params) {
      const qs = new URLSearchParams();
      for (const [k, v] of Object.entries(params)) {
        if (v !== undefined && v !== null && v !== "") {
          qs.set(k, String(v));
        }
      }
      const query = qs.toString();
      if (query) url += `?${query}`;
    }

    const headers = { "xi-api-key": this.apiKey };
    let body;
    if (formData) {
      body = formData;
    } else if (jsonBody !== null) {
      headers["Content-Type"] = "application/json";
      body = JSON.stringify(jsonBody);
    }

    const res = await fetch(url, { method, headers, body });
    const raw = await res.text();
    let data;
    try {
      data = JSON.parse(raw);
    } catch {
      throw new SpeakBoxAPIError(`Non-JSON response (${res.status}): ${raw.slice(0, 300)}`, {
        statusCode: res.status,
      });
    }

    if (!res.ok) {
      const msg = data?.message || data?.error || `HTTP ${res.status}`;
      throw new SpeakBoxAPIError(String(msg), { statusCode: res.status, payload: data });
    }
    return data;
  }

  healthCheck() {
    return this._request("GET", "/v1/health-check");
  }

  getCredits() {
    return this._request("GET", "/v1/credits");
  }

  listProviders() {
    return this._request("GET", "/v1/providers");
  }

  listModels(provider = null) {
    return this._request("GET", "/v1/models", { params: provider ? { provider } : null });
  }

  listVoices({ provider, language, gender, search, page = 1, limit = 50 } = {}) {
    return this._request("GET", "/v1/voices", {
      params: { provider, language, gender, search, page, limit },
    });
  }

  createTTS({
    voiceId,
    text,
    provider = "kingcong",
    modelId = "vieten_speech",
    speed = 1.0,
    pitch = 1.0,
    vol = 1.0,
    exportSrt = true,
  }) {
    if (!voiceId) throw new Error("voiceId is required.");
    return this._request("POST", `/v1/text-to-speech/${encodeURIComponent(voiceId)}`, {
      jsonBody: {
        text,
        provider,
        model_id: modelId,
        speed,
        pitch,
        vol,
        export_srt: exportSrt,
      },
    });
  }

  getTask(taskId) {
    return this._request("GET", `/v1/task/${encodeURIComponent(taskId)}`);
  }

  listTasks({ page = 1, limit = 20 } = {}) {
    return this._request("GET", "/v1/tasks", { params: { page, limit } });
  }

  async waitForTask(taskId, { pollIntervalMs = 1500, timeoutMs = 180000 } = {}) {
    const deadline = Date.now() + timeoutMs;
    while (true) {
      const result = await this.getTask(taskId);
      const status = String(result.task_status || result.status || "").toLowerCase();
      if (status === "done" || status === "completed") return result;
      if (status === "failed" || status === "error") {
        throw new SpeakBoxAPIError(result.error || result.message || "Task failed", { payload: result });
      }
      if (Date.now() >= deadline) {
        throw new Error(`Timed out waiting for task ${taskId} after ${timeoutMs}ms`);
      }
      await new Promise((r) => setTimeout(r, pollIntervalMs));
    }
  }

  async synthesizeAndWait(options) {
    const submitted = await this.createTTS(options);
    if (!submitted?.task_id) return submitted;
    return this.waitForTask(submitted.task_id, {
      pollIntervalMs: options.pollIntervalMs,
      timeoutMs: options.timeoutMs,
    });
  }

  async cloneVoice({ name, filePath = null, audioUrl = null, provider = "kingcong", description = "" }) {
    if (!filePath && !audioUrl) throw new Error("Provide either filePath or audioUrl.");
    const form = new FormData();
    form.set("name", name);
    form.set("provider", provider);
    if (description) form.set("description", description);
    if (audioUrl) {
      form.set("audio_url", audioUrl);
    } else {
      const bytes = await readFile(filePath);
      form.set("file", new Blob([bytes]), basename(filePath));
    }
    return this._request("POST", "/v1/voices/clone", { formData: form });
  }

  listClonedVoices() {
    return this._request("GET", "/v1/voices/cloned");
  }

  async speechToText({ filePath = null, audioUrl = null, language = "vi", responseFormat = "json" }) {
    if (!filePath && !audioUrl) throw new Error("Provide either filePath or audioUrl.");
    const form = new FormData();
    form.set("language", language);
    form.set("response_format", responseFormat);
    if (audioUrl) {
      form.set("audio_url", audioUrl);
    } else {
      const bytes = await readFile(filePath);
      form.set("file", new Blob([bytes]), basename(filePath));
    }
    return this._request("POST", "/v1/speech-to-text", { formData: form });
  }

  createDubbing({ videoUrl, sourceLang = "en", targetLang = "vi", voiceClone = true }) {
    return this._request("POST", "/v1/dubbing", {
      jsonBody: {
        video_url: videoUrl,
        source_lang: sourceLang,
        target_lang: targetLang,
        voice_clone: voiceClone,
      },
    });
  }
}
