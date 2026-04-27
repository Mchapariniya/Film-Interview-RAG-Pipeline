#!/usr/bin/env python3
"""
ollama_client.py
Shared Ollama helper used by all tagging and chat scripts.

Ollama must be running locally:
    ollama serve          (starts the server on http://localhost:11434)
    ollama pull qwen2.5:7b

All pipeline scripts import call_llm() from here — no API key needed.
"""

import json
import time
import requests

# ── Default settings ──────────────────────────────────────────────────────────
OLLAMA_URL   = "http://localhost:11434"
DEFAULT_MODEL = "qwen2.5:7b"   # best multilingual model for German+English


# ── Connection check ──────────────────────────────────────────────────────────

def check_ollama(model: str = DEFAULT_MODEL) -> bool:
    """
    Verify Ollama is running and the requested model is available.
    Prints helpful instructions if anything is missing.
    Returns True if ready, False otherwise.
    """
    # 1. Check server
    try:
        resp = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        resp.raise_for_status()
    except requests.exceptions.ConnectionError:
        print("ERROR: Ollama server is not running.")
        print("  Start it with:  ollama serve")
        return False
    except Exception as e:
        print(f"ERROR: Could not reach Ollama at {OLLAMA_URL}: {e}")
        return False

    # 2. Check model is pulled
    available = [m["name"] for m in resp.json().get("models", [])]
    # Normalize: "qwen2.5:7b" matches "qwen2.5:7b" or "qwen2.5:latest" etc.
    model_base = model.split(":")[0]
    found = any(model_base in a for a in available)

    if not found:
        print(f"ERROR: Model '{model}' is not pulled.")
        print(f"  Pull it with:  ollama pull {model}")
        print(f"  Available models: {available or 'none'}")
        return False

    print(f"Ollama ready — model: {model}  url: {OLLAMA_URL}")
    return True


# ── Core call ─────────────────────────────────────────────────────────────────

def call_llm(prompt: str,
             model: str = DEFAULT_MODEL,
             temperature: float = 0.1,
             max_retries: int = 3,
             timeout: int = 120) -> str:
    """
    Send a prompt to Ollama and return the response text.

    Args:
        prompt      : Full prompt string
        model       : Ollama model name (default: qwen2.5:7b)
        temperature : Lower = more deterministic (0.1 is good for JSON output)
        max_retries : Number of retry attempts on failure
        timeout     : HTTP timeout in seconds per attempt

    Returns:
        Raw response text from the model.
    """
    payload = {
        "model":  model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": temperature,
            "num_predict": 512,     # max tokens to generate
        },
    }

    for attempt in range(max_retries):
        try:
            resp = requests.post(
                f"{OLLAMA_URL}/api/generate",
                json=payload,
                timeout=timeout,
            )
            resp.raise_for_status()
            return resp.json().get("response", "").strip()

        except requests.exceptions.Timeout:
            wait = 2 ** attempt
            print(f"    Timeout on attempt {attempt+1}/{max_retries}. "
                  f"Waiting {wait}s...")
            time.sleep(wait)

        except requests.exceptions.ConnectionError:
            print(f"    Connection error on attempt {attempt+1}/{max_retries}. "
                  f"Is 'ollama serve' running?")
            time.sleep(3)

        except Exception as e:
            wait = 2 ** attempt
            print(f"    Error on attempt {attempt+1}/{max_retries}: {e}. "
                  f"Waiting {wait}s...")
            time.sleep(wait)

    print(f"    All {max_retries} attempts failed. Returning empty string.")
    return ""


# ── JSON extraction helper ─────────────────────────────────────────────────────

def extract_json(raw: str):
    """
    Robustly extract JSON from a model response that may contain
    markdown fences, explanatory text, or trailing commas.

    Returns parsed Python object, or None on failure.
    """
    # 1. Strip markdown code fences
    if "```" in raw:
        parts = raw.split("```")
        # Take the first fenced block
        for p in parts[1:]:
            candidate = p.strip()
            if candidate.startswith("json"):
                candidate = candidate[4:].strip()
            try:
                return json.loads(candidate)
            except Exception:
                continue

    # 2. Try to find the first [ or { and parse from there
    for start_char, end_char in [("[", "]"), ("{", "}")]:
        start = raw.find(start_char)
        end   = raw.rfind(end_char)
        if start != -1 and end != -1 and end > start:
            candidate = raw[start : end + 1]
            try:
                return json.loads(candidate)
            except Exception:
                pass

    # 3. Last resort: try the whole string
    try:
        return json.loads(raw)
    except Exception:
        return None


# ── Chat (multi-turn) ─────────────────────────────────────────────────────────

def chat(messages: list,
         model: str = DEFAULT_MODEL,
         system: str = "",
         temperature: float = 0.3,
         timeout: int = 180) -> str:
    """
    Multi-turn chat via Ollama /api/chat endpoint.

    Args:
        messages    : List of {"role": "user"/"assistant", "content": "..."}
        model       : Ollama model name
        system      : System prompt string
        temperature : Sampling temperature

    Returns:
        Assistant response text.
    """
    payload = {
        "model":    model,
        "messages": messages,
        "stream":   False,
        "options":  {"temperature": temperature, "num_predict": 1024},
    }
    if system:
        payload["system"] = system

    try:
        resp = requests.post(
            f"{OLLAMA_URL}/api/chat",
            json=payload,
            timeout=timeout,
        )
        resp.raise_for_status()
        return resp.json().get("message", {}).get("content", "").strip()
    except Exception as e:
        print(f"  Chat error: {e}")
        return "Sorry, I could not generate a response. Is Ollama running?"
