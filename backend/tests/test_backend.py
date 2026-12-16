import os
import sys
import io
import gzip
import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from backend.app.main import app
from backend.app.storage.database import init_db
from backend.app.services.llm_service import OllamaProvider

init_db()
client = TestClient(app)

def test_health_endpoint():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] in ("healthy", "degraded")
    assert data["project"] == "GeneCopilot AI"
    assert "timestamp" in data

def test_invalid_assembly_rejection():
    # Attempt upload of incompatible assembly VCF
    incomp_vcf = "data/processed/inference/sample_incompatible_grch37.vcf"
    with open(incomp_vcf, "rb") as f:
        resp = client.post(
            "/api/analyses",
            files={"file": ("sample_incompatible_grch37.vcf", f, "text/plain")},
            data={"assembly": "GRCh38"}
        )
    assert resp.status_code == 400
    assert "Incompatible Reference Assembly" in resp.json()["detail"]

def test_valid_vcf_submission_and_lifecycle():
    valid_vcf = "data/processed/inference/sample_patient_grch38.vcf"
    with open(valid_vcf, "rb") as f:
        resp = client.post(
            "/api/analyses",
            files={"file": ("sample_patient_grch38.vcf", f, "text/plain")},
            data={"assembly": "GRCh38"}
        )
    assert resp.status_code == 200
    data = resp.json()
    run_id = data["run_id"]
    assert run_id.startswith("run_")
    assert data["status"] == "queued"
    
    # Wait or poll for completion (local execution takes ~1 sec)
    import time
    for _ in range(15):
        time.sleep(0.5)
        status_resp = client.get(f"/api/analyses/{run_id}")
        assert status_resp.status_code == 200
        status_data = status_resp.json()
        if status_data["status"] == "completed":
            break
            
    assert status_data["status"] == "completed"
    assert status_data["total_variants"] == 10
    assert status_data["high_priority_count"] > 0
    
    # Check variants listing
    var_resp = client.get(f"/api/analyses/{run_id}/variants?page=1&page_size=5")
    assert var_resp.status_code == 200
    var_data = var_resp.json()
    assert var_data["total_variants"] == 10
    assert len(var_data["variants"]) == 5
    
    # Check variant detail
    top_var = var_data["variants"][0]
    detail_resp = client.get(f"/api/analyses/{run_id}/variants/{top_var['variant_id_norm']}")
    assert detail_resp.status_code == 200
    detail_data = detail_resp.json()
    assert detail_data["prioritization_score"] >= 0.50
    assert len(detail_data["top_shap_features"]) > 0
    
    # Check evidence retrieval
    ev_resp = client.get(f"/api/analyses/{run_id}/variants/{top_var['variant_id_norm']}/evidence")
    assert ev_resp.status_code == 200
    ev_data = ev_resp.json()
    assert "evidence_sufficiency" in ev_data
    assert len(ev_data["gene_level_evidence"]) > 0

    # Check conflict detection endpoint
    conf_resp = client.get(f"/api/analyses/{run_id}/variants/{top_var['variant_id_norm']}/conflicts")
    assert conf_resp.status_code == 200
    conf_data = conf_resp.json()
    assert "conflict_type" in conf_data
    assert "severity" in conf_data

    # Check grounded explanation generation endpoint
    with patch.object(
        OllamaProvider,
        "generate",
        return_value="Synthesized explanation: Pathogenic variant in BRCA1 (PMID: 12345678, MONDO:0008184)."
    ):
        exp_resp = client.post(f"/api/analyses/{run_id}/variants/{top_var['variant_id_norm']}/explanation")
        assert exp_resp.status_code == 200
        exp_data = exp_resp.json()
        assert "explanation_markdown" in exp_data
        assert "citation_audit" in exp_data
        assert exp_data["gene_symbol"] == top_var["gene_symbol"]

        # Check chat interaction and history lifecycle
        chat_resp = client.post(
            f"/api/analyses/{run_id}/chat",
            json={"message": "Explain candidate driver", "variant_id": top_var["variant_id_norm"]}
        )
        assert chat_resp.status_code == 200
        chat_data = chat_resp.json()
        assert "reply" in chat_data

    hist_resp = client.get(f"/api/analyses/{run_id}/chat/history?variant_id={top_var['variant_id_norm']}")
    assert hist_resp.status_code == 200
    assert len(hist_resp.json()) == 2  # 1 user + 1 assistant

    del_resp = client.delete(f"/api/analyses/{run_id}/chat/history?variant_id={top_var['variant_id_norm']}")
    assert del_resp.status_code == 200
    
    # Check CSV export
    csv_resp = client.get(f"/api/analyses/{run_id}/report?format=csv")
    assert csv_resp.status_code == 200
    assert "priority_rank" in csv_resp.text
    
    # Check JSON export
    json_resp = client.get(f"/api/analyses/{run_id}/report?format=json")
    assert json_resp.status_code == 200
    assert json_resp.json()["metadata"]["reference_assembly"] == "GRCh38"
    
    # Check HTML report export
    html_resp = client.get(f"/api/analyses/{run_id}/report?format=html")
    assert html_resp.status_code == 200
    assert "GeneCopilot AI" in html_resp.text
    assert "Prioritized Variant Rankings" in html_resp.text

def test_path_traversal_protection():
    # Attempt path traversal on run_id
    resp = client.get("/api/analyses/../../etc/passwd")
    assert resp.status_code in (404, 400)


def test_nonexistent_analysis_and_variant_404():
    # Non-existent run ID
    resp = client.get("/api/analyses/run_nonexistent_12345")
    assert resp.status_code == 404
    
    # Non-existent variant on non-existent run
    resp2 = client.get("/api/analyses/run_nonexistent_12345/variants/chr1-100-A-T")
    assert resp2.status_code == 404


def test_empty_search_results_handling():
    # Submit search that matches no variant in an active run
    # Query a known completed run
    runs_resp = client.get("/api/analyses?limit=1")
    if runs_resp.status_code == 200 and runs_resp.json().get("runs"):
        run_id = runs_resp.json()["runs"][0]["run_id"]
        resp = client.get(f"/api/analyses/{run_id}/variants?search=NONEXISTENT_GENE_XYZ")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_variants"] == 0
        assert len(data["variants"]) == 0


def test_invalid_file_extension_rejection():
    # Attempt upload of non-VCF file
    resp = client.post(
        "/api/analyses",
        files={"file": ("malicious_payload.exe", b"MZ...", "application/octet-stream")},
        data={"assembly": "GRCh38"}
    )
    assert resp.status_code == 400
    assert "Invalid file format" in resp.json()["detail"]


def test_upload_file_below_limit():
    from backend.app.config import settings
    import shutil
    valid_vcf = "data/processed/inference/sample_patient_grch38.vcf"
    with patch("backend.app.api.routes_analyses.submit_analysis_job"):
        with open(valid_vcf, "rb") as f:
            resp = client.post(
                "/api/analyses",
                files={"file": ("sample_below_limit.vcf", f, "text/plain")},
                data={"assembly": "GRCh38"}
            )
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "queued"
        assert data["file_size_bytes"] < settings.MAX_UPLOAD_SIZE_BYTES
        shutil.rmtree(os.path.join(settings.ANALYSES_DIR, data["run_id"]), ignore_errors=True)


def test_upload_file_at_permitted_limit():
    from backend.app.config import settings
    import shutil
    # Boundary test: file size exactly equals MAX_UPLOAD_SIZE_BYTES
    content = (
        b"##fileformat=VCFv4.2\n##reference=GRCh38\n"
        b"#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\n"
        b"chr17\t43093215\trs1\tTAC\tT\t100\tPASS\tGENE=BRCA1\n"
    )
    test_limit = len(content) + 50
    pad_len = test_limit - len(content)
    exact_file = content + b"##comment=" + b"A" * (pad_len - 11) + b"\n"
    assert len(exact_file) == test_limit

    with patch.object(settings, "MAX_UPLOAD_SIZE_BYTES", test_limit), patch("backend.app.api.routes_analyses.submit_analysis_job"):
        resp = client.post(
            "/api/analyses",
            files={"file": ("sample_at_limit.vcf", io.BytesIO(exact_file), "text/plain")},
            data={"assembly": "GRCh38"}
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "queued"
        shutil.rmtree(os.path.join(settings.ANALYSES_DIR, data["run_id"]), ignore_errors=True)


def test_upload_file_above_limit_returns_413():
    from backend.app.config import settings
    # Test boundary where file_size = limit + 1
    content = (
        b"##fileformat=VCFv4.2\n##reference=GRCh38\n"
        b"#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\n"
        b"chr17\t43093215\trs1\tTAC\tT\t100\tPASS\tGENE=BRCA1\n"
    )
    test_limit = len(content)
    oversized = content + b"ExtraBytePastThePermittedLimit\n"

    with patch.object(settings, "MAX_UPLOAD_SIZE_BYTES", test_limit):
        resp = client.post(
            "/api/analyses",
            files={"file": ("sample_oversized.vcf", io.BytesIO(oversized), "text/plain")},
            data={"assembly": "GRCh38"}
        )
        assert resp.status_code == 413
        assert "File exceeds maximum upload size" in resp.json()["detail"]

    # Also test production limit: stream > 200 MiB
    class LargeStream(io.RawIOBase):
        def __init__(self, total_size):
            self.total = total_size
            self.read_count = 0
        def readinto(self, b):
            if self.read_count >= self.total:
                return 0
            n = min(len(b), self.total - self.read_count)
            b[:n] = b"#" * n
            self.read_count += n
            return n

    oversized_stream = LargeStream((200 * 1024 * 1024) + 1024)
    resp_prod = client.post(
        "/api/analyses",
        files={"file": ("sample_over_200m.vcf", oversized_stream, "text/plain")},
        data={"assembly": "GRCh38"}
    )
    assert resp_prod.status_code == 413
    assert resp_prod.json()["detail"] == "File exceeds maximum upload size of 200 MiB."


def test_compressed_vcf_with_excessive_decompressed_size_returns_413():
    from backend.app.config import settings
    # Build a small compressed file that decompresses into an oversized stream
    bio = io.BytesIO()
    with gzip.GzipFile(fileobj=bio, mode="wb", compresslevel=1) as gz:
        gz.write(b"##fileformat=VCFv4.2\n##reference=GRCh38\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\n")
        gz.write(b"##comment=" + b"Z" * (200 * 1024) + b"\n")
    compressed_bytes = bio.getvalue()

    # Set MAX_DECOMPRESSED_SIZE_BYTES to 100 KB
    with patch.object(settings, "MAX_DECOMPRESSED_SIZE_BYTES", 100 * 1024):
        resp = client.post(
            "/api/analyses",
            files={"file": ("bomb.vcf.gz", io.BytesIO(compressed_bytes), "application/gzip")},
            data={"assembly": "GRCh38"}
        )
        assert resp.status_code == 413
        assert "Decompressed file size exceeds safety ceiling" in resp.json()["detail"]


def test_variant_limit_5000_enforced():
    from backend.app.services.inference_service import InferenceService
    header = "##fileformat=VCFv4.2\n##reference=GRCh38\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\n"
    variant_lines = "".join(f"chr1\t{10000 + i}\t.\tA\tG\t100\tPASS\tGENE=TEST\n" for i in range(5001))
    vcf_content = (header + variant_lines).encode("utf-8")

    # 1. Test pre-flight upload rejection
    resp = client.post(
        "/api/analyses",
        files={"file": ("too_many_variants.vcf", io.BytesIO(vcf_content), "text/plain")},
        data={"assembly": "GRCh38"}
    )
    assert resp.status_code == 400
    assert "Variant limit exceeded" in resp.json()["detail"]
    assert "5,000" in resp.json()["detail"]

    # 2. Test InferenceService.validate_vcf directly raises ValueError
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".vcf", delete=False) as tf:
        tf.write(header + variant_lines)
        tmp_name = tf.name
    try:
        with pytest.raises(ValueError, match="Variant limit exceeded"):
            InferenceService.validate_vcf(tmp_name, user_assembly="GRCh38")
    finally:
        if os.path.exists(tmp_name):
            os.remove(tmp_name)


def test_valid_vcf_gz_submission():
    from backend.app.config import settings
    import shutil
    # Valid .vcf.gz with 2 variants
    content = (
        b"##fileformat=VCFv4.2\n##reference=GRCh38\n"
        b"#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\n"
        b"chr17\t43093215\trs886040024\tTAC\tT\t100\tPASS\tGENE=BRCA1\n"
        b"chr20\t58888000\t.\tA\tG\t90\tPASS\tGENE=GNAS\n"
    )
    bio = io.BytesIO()
    with gzip.GzipFile(fileobj=bio, mode="wb") as gz:
        gz.write(content)
    gz_bytes = bio.getvalue()

    with patch("backend.app.api.routes_analyses.submit_analysis_job"):
        resp = client.post(
            "/api/analyses",
            files={"file": ("sample_compressed.vcf.gz", io.BytesIO(gz_bytes), "application/gzip")},
            data={"assembly": "GRCh38"}
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "queued"
        assert data["filename"] == "sample_compressed.vcf.gz"
        shutil.rmtree(os.path.join(settings.ANALYSES_DIR, data["run_id"]), ignore_errors=True)


