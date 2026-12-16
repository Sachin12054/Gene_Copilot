import os
from pydantic import BaseModel

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

class Settings(BaseModel):
    PROJECT_NAME: str = "GeneCopilot AI"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"
    
    # Storage and Artifact Paths
    DATA_DIR: str = os.path.join(BASE_DIR, "data")
    MODELS_DIR: str = os.path.join(BASE_DIR, "models")
    ANALYSES_DIR: str = os.path.join(BASE_DIR, "data", "analyses")
    DB_PATH: str = os.path.join(BASE_DIR, "data", "genecopilot.db")
    
    MODEL_PATH: str = os.path.join(BASE_DIR, "models", "xgboost_gene_heldout.joblib")
    PREPROCESSOR_PATH: str = os.path.join(BASE_DIR, "models", "preprocessor_gene_heldout.joblib")
    CLINGEN_CSV: str = os.path.join(BASE_DIR, "data", "processed", "evidence", "clingen_gene_disease_validity_normalized.csv")
    CLINVAR_PARQUET: str = os.path.join(BASE_DIR, "data", "processed", "clinvar", "clinvar_training_candidates.parquet")
    VEP_CACHE_JSON: str = os.path.join(BASE_DIR, "data", "processed", "annotations", "vep_cache.json")
    PUBMED_SAMPLE_JSON: str = os.path.join(BASE_DIR, "data", "external", "pubmed", "pubmed_sample_results.json")
    PUBMED_CACHE_JSON: str = os.path.join(BASE_DIR, "data", "external", "pubmed", "pubmed_cache.json")
    
    # Limits & Security Guardrails
    MAX_UPLOAD_SIZE_BYTES: int = 200 * 1024 * 1024  # 200 MiB (209,715,200 bytes)
    MAX_DECOMPRESSED_SIZE_BYTES: int = 500 * 1024 * 1024  # 500 MiB safety ceiling against gzip bombs
    MAX_VARIANTS_PER_RUN: int = 5000
    ALLOWED_ASSEMBLIES: list[str] = ["GRCh38", "hg38"]

    # Local Ollama Configuration
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "")
    OLLAMA_TIMEOUT_SECONDS: int = int(os.getenv("OLLAMA_TIMEOUT_SECONDS", "120"))
    OLLAMA_NUM_CTX: int = int(os.getenv("OLLAMA_NUM_CTX", "4096"))
    OLLAMA_NUM_PREDICT: int = int(os.getenv("OLLAMA_NUM_PREDICT", "1024"))
    OLLAMA_KEEP_ALIVE: str = os.getenv("OLLAMA_KEEP_ALIVE", "15m")

settings = Settings()
os.makedirs(settings.ANALYSES_DIR, exist_ok=True)
