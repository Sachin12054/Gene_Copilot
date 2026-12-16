import urllib.request
import urllib.error
import json
import time

def call(url, method='GET', data=None):
    req = urllib.request.Request(url, method=method)
    if data:
        req.add_header('Content-Type', 'application/json')
        body = json.dumps(data).encode('utf-8')
    else:
        body = None
    with urllib.request.urlopen(req, data=body, timeout=30) as r:
        return json.loads(r.read().decode())

print("--- 1. Initial status ---")
s1 = call('http://127.0.0.1:8000/api/llm/status')
print(f"Status: {s1.get('status')}")
print(f"Generation Ready: {s1.get('generation_ready')}")
print(f"Active Model: {s1.get('selected_model')}")
print(f"Installed Models: {s1.get('installed_models')}")

print("\n--- 2. Probe Current Model ---")
s_probe = call('http://127.0.0.1:8000/api/llm/status?probe=true')
print(f"Post-probe Status: {s_probe.get('status')}")
print(f"Post-probe Generation Ready: {s_probe.get('generation_ready')}")
print(f"Probe Latency: {s_probe.get('probe_latency_ms')} ms")

print("\n--- 3. Dynamic Model Switch to qwen-coder-3b:latest ---")
sel = call('http://127.0.0.1:8000/api/llm/select-model', method='POST', data={'model_name': 'qwen-coder-3b:latest'})
print(f"Switch Response Status: {sel.get('status')}")
print(f"Selected Model: {sel.get('selected_model')}")

print("\n--- 4. Probe Switched Model ---")
s_probe2 = call('http://127.0.0.1:8000/api/llm/status?probe=true')
print(f"Switched Model Post-probe Status: {s_probe2.get('status')}")
print(f"Switched Model Generation Ready: {s_probe2.get('generation_ready')}")
print(f"Switched Model Probe Latency: {s_probe2.get('probe_latency_ms')} ms")

print("\n--- 5. Switch Back to gemma-3-4b:latest ---")
sel2 = call('http://127.0.0.1:8000/api/llm/select-model', method='POST', data={'model_name': 'gemma-3-4b:latest'})
print(f"Back to Gemma Status: {sel2.get('status')}")
print(f"Selected Model: {sel2.get('selected_model')}")

print("\n--- 6. Reject Non-Existent Model ---")
try:
    call('http://127.0.0.1:8000/api/llm/select-model', method='POST', data={'model_name': 'nonexistent_model:latest'})
    print("ERROR: Should not have succeeded!")
except urllib.error.HTTPError as he:
    print(f"Successfully rejected with HTTP {he.code}: {he.read().decode()[:140]}")
