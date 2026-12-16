#!/usr/bin/env python3
"""
scripts/verify_real_ollama_requests.py
--------------------------------------
Executes real, live explanation and chat requests through the FastAPI application
to local Ollama without ANY mocks or patches.
Records:
- Active model selected
- HTTP response code
- Real generation outcome
- Citation validation audit results
"""

import sys
import os
import json
import time
import urllib.request

# Ensure root in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.storage.database import init_db
from backend.app.services.llm_service import LLMService

def run_real_verification():
    print("=" * 70)
    print("STEP 1: Check Local Ollama Daemon Status")
    print("=" * 70)
    
    status = LLMService.get_status()
    print(f"Ollama Status: {json.dumps(status, indent=2)}")
    
    if not status.get("is_connected"):
        print("BLOCKER: Ollama is not reachable at http://127.0.0.1:11434. Ensure 'ollama serve' is running.")
        sys.exit(1)
        
    active_model = status.get("selected_model")
    print(f"Active Model: {active_model}")
    print(f"Installed Models: {status.get('installed_models')}")

    print("\n" + "=" * 70)
    print("STEP 2: Submit Valid VCF Analysis to Obtain Real Candidate Record")
    print("=" * 70)
    
    init_db()
    client = TestClient(app)
    
    vcf_path = "data/processed/inference/sample_patient_grch38.vcf"
    with open(vcf_path, "rb") as f:
        resp = client.post(
            "/api/analyses",
            files={"file": ("sample_patient_grch38.vcf", f, "text/plain")},
            data={"assembly": "GRCh38"}
        )
    print(f"Upload HTTP Status: {resp.status_code}")
    assert resp.status_code == 200, f"Upload failed: {resp.text}"
    run_id = resp.json()["run_id"]
    print(f"Created Analysis Run ID: {run_id}")
    
    # Wait for completion
    for _ in range(20):
        time.sleep(0.5)
        st = client.get(f"/api/analyses/{run_id}").json()
        if st["status"] == "completed":
            break
            
    print(f"Analysis status: {st['status']}, total variants: {st['total_variants']}")
    
    # Fetch top variant
    var_resp = client.get(f"/api/analyses/{run_id}/variants?page=1&page_size=1").json()
    top_var = var_resp["variants"][0]
    vid = top_var["variant_id_norm"]
    gene = top_var["gene_symbol"]
    score = top_var["prioritization_score"]
    print(f"Top Candidate: {vid} (Gene: {gene}, Prioritization Score: {score:.4f})")

    print("\n" + "=" * 70)
    print("STEP 3: Execute Real Grounded Explanation Request (POST /explanation)")
    print("=" * 70)
    
    start_t = time.time()
    exp_resp = client.post(f"/api/analyses/{run_id}/variants/{vid}/explanation")
    elapsed = time.time() - start_t
    
    print(f"HTTP Status: {exp_resp.status_code}")
    print(f"Elapsed Time: {elapsed:.2f}s")
    
    if exp_resp.status_code != 200:
        print(f"FAILED Explanation Request: {exp_resp.text}")
        sys.exit(1)
        
    exp_data = exp_resp.json()
    print(f"Provider: {exp_data.get('provider')}")
    print(f"Conflict Status: {exp_data.get('conflict_status')}")
    print(f"Citation Audit: {json.dumps(exp_data.get('citation_audit'), indent=2)}")
    print("\nGenerated Explanation Excerpt (First 500 chars):")
    print("-" * 50)
    print(exp_data.get("explanation_markdown", "")[:500])
    print("...\n" + "-" * 50)

    print("\n" + "=" * 70)
    print("STEP 4: Execute Real Research Chat Request (POST /chat)")
    print("=" * 70)
    
    chat_prompt = (
        f"Why was variant {vid} in gene {gene} assigned a prioritization score of {score:.4f}? "
        "Briefly summarize the primary SHAP features and clinical evidence."
    )
    print(f"User Prompt: {chat_prompt}")
    
    start_t = time.time()
    chat_resp = client.post(
        f"/api/analyses/{run_id}/chat",
        json={"message": chat_prompt, "variant_id": vid}
    )
    chat_elapsed = time.time() - start_t
    
    print(f"HTTP Status: {chat_resp.status_code}")
    print(f"Elapsed Time: {chat_elapsed:.2f}s")
    
    if chat_resp.status_code != 200:
        print(f"FAILED Chat Request: {chat_resp.text}")
        sys.exit(1)
        
    chat_data = chat_resp.json()
    print(f"Chat Provider: {chat_data.get('provider')}")
    print(f"Turn Count: {chat_data.get('turn_count')}")
    if chat_data.get("citation_audit"):
        print(f"Chat Citation Audit: {json.dumps(chat_data.get('citation_audit'), indent=2)}")
    print("\nAssistant Reply Excerpt (First 500 chars):")
    print("-" * 50)
    print(chat_data.get("reply", "")[:500])
    print("...\n" + "-" * 50)
    
    print("\n" + "=" * 70)
    print("REAL OLLAMA VERIFICATION COMPLETED WITH 100% SUCCESS!")
    print("=" * 70)

if __name__ == "__main__":
    run_real_verification()
