# Workspace AI Execution Policy & Guidelines (AGENTS.md)

## 1. Mandatory Local-First AI Execution Policy ($0 Cloud Spend)
All agents, scripts, pipelines, background automations, and scrapers operating within this repository MUST adhere strictly to 100% local execution. Under no circumstances should paid cloud APIs or cloud LLMs be invoked without explicit, direct user authorization.

### Key Rules
- **$0 Cloud Spend Target:** All text generation, puzzle breakdowns, metadata synthesis, and structuring must run locally at zero marginal cost.
- **Strict Prohibitions:**
  - Do NOT import or call `google.genai` or `google.generativeai`.
  - Do NOT use `LocalAgentConfig` pointing to cloud endpoints.
  - Do NOT configure or pass `GEMINI_API_KEY` for script executions.
  - Do NOT reference `gemini-*` models in any script or workflow.

---

## 2. Standard Local LLM Inference Routing

### A. Local Ollama (`gemma4-fast`)
- **Base Endpoint:** `http://localhost:11434/v1`
- **Native Generate Endpoint:** `http://localhost:11434/api/generate`
- **Model Name:** `gemma4-fast` (local Ollama instance running on HP Z2 Workstation)
- **JSON Formatting:** Always pass `"format": "json"` when expecting structured JSON output, or parse with Pydantic via `model_validate_json()`.

```python
import json
import urllib.request

req_data = json.dumps({
    "model": "gemma4-fast",
    "prompt": prompt_text,
    "format": "json",
    "stream": False,
    "options": {"temperature": 0.2}
}).encode("utf-8")

req = urllib.request.Request(
    "http://localhost:11434/api/generate",
    data=req_data,
    headers={"Content-Type": "application/json"}
)
with urllib.request.urlopen(req, timeout=45) as resp:
    result = json.loads(resp.read().decode("utf-8"))
    raw_json = result.get("response", "{}")
```

### B. Global AI Router (`ai_router.py`)
- **Script Path:** `C:\Scripts\ai_router.py`
- **Execution Mode:** Always use `mode="local"`.
- **SDK Configuration:** `LocalOpenAIAgentConfig(base_url="http://localhost:11434/v1", model="gemma4-fast").lightweight()`

---

## 3. Media, Audio & Video Processing Guardrails
- **Text-to-Speech (TTS):** Use local `edge-tts` (`en-US-ChristopherNeural`, `en-GB-RyanNeural`, `en-US-GuyNeural`). Never configure paid cloud voice APIs (e.g. ElevenLabs, Google Cloud TTS).
- **Speech-to-Text / Captions:** Use local `stable_whisper` running on local GPU/CPU.
- **Video Rendering:** Render video frames locally using Playwright/Chromium and encode via FFmpeg with local NVIDIA GPU hardware acceleration (`h264_nvenc`).
- **Asset Sourcing:** Re-use local visual assets (Approach A library reuse). Never call paid cloud image or video generation APIs.

---

## 4. Fail-Closed Budget Guard
- If `http://localhost:11434` is unreachable or Ollama is offline:
  1. The script should attempt to launch `ollama serve` locally.
  2. If still unreachable, the script MUST fail closed and log an error.
  3. **NEVER** silently fail over or fall back to any cloud API.

---

## 5. Mandatory Welcoming, Friendly & Non-Condescending Voice Policy (`CHK-012`)
All site HTML pages (`public/*.html`, `public/guides/*.html`, `public/breakdowns/*.html`), interactive mini-labs, YouTube/social copy, and local Ollama prompts MUST follow a **warm, welcoming, peer-to-peer Morning Puzzle Companion voice**:
- **Be Encouraging & Respectful:** Treat every visitor as an intelligent, curious equal enjoying a daily word puzzle over morning coffee.
- **Avoid Scolding or Elitist Language:** Never use shaming, scolding, or condescending terms such as *"careless readers"*, *"casual guessers"*, *"elite solvers"*, *"fooling you"*, *"guessing blindly"*, *"gibberish"*, *"definition matching useless"*, *"Do not panic"*, *"glaringly obvious"*, *"ruthlessly"*, or `"Wrong quartet!"`.
- **Avoid Patronizing Labels:** Never frame accessibility or usability features patronizingly toward age groups (e.g., avoid *"senior players"* or `#SeniorGames`); design warmly and universally for all readers.
- **Verification Gate:** Every build must pass **`CHK-012 (Welcoming & Non-Condescending Tone Mandate)`** in `audit_phase3_readiness.py`.
