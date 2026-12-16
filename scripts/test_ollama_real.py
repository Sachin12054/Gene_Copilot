import urllib.request
import urllib.error
import json
import time

def check_ollama(base_url="http://127.0.0.1:11434"):
    print(f"Checking Ollama tags at {base_url}/api/tags...")
    try:
        req = urllib.request.Request(f"{base_url}/api/tags")
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            models = [m["name"] for m in data.get("models", [])]
            print(f"Installed models ({len(models)}): {models}")
            return models
    except Exception as e:
        print(f"Failed to query tags: {e}")
        return []

def test_chat(base_url="http://127.0.0.1:11434", model_name="qwen-coder-3b:latest", timeout=60):
    print(f"\nTesting generation with model '{model_name}' (timeout={timeout}s)...")
    payload = {
        "model": model_name,
        "messages": [
            {"role": "user", "content": "Respond with: 'OLLAMA_INTEGRATION_SUCCESS'"}
        ],
        "stream": False
    }
    t0 = time.time()
    try:
        req = urllib.request.Request(
            f"{base_url}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            elapsed = time.time() - t0
            content = data.get("message", {}).get("content", "")
            print(f"Success in {elapsed:.2f}s! Response:")
            print(content)
            return True, content
    except Exception as e:
        elapsed = time.time() - t0
        print(f"Failed after {elapsed:.2f}s: {type(e).__name__} - {e}")
        return False, str(e)

if __name__ == "__main__":
    models = check_ollama()
    if models:
        # Try qwen-coder-3b:latest first as it's already in VRAM
        target = "qwen-coder-3b:latest" if "qwen-coder-3b:latest" in models else models[0]
        test_chat(model_name=target, timeout=90)
