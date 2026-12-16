import os
import json
import logging
from typing import Dict, Any, Tuple
import pandas as pd
from backend.app.config import settings

# Import biological logic from scripts
from scripts.vcf_inference_pipeline import (
    validate_vcf_header, parse_vcf_records, annotate_and_build_features,
    run_vcf_inference, EXPECTED_NUM_COLS, EXPECTED_CAT_COLS
)

logger = logging.getLogger("inference_service")

class InferenceService:
    @staticmethod
    def validate_vcf(vcf_path: str, user_assembly: str = "GRCh38") -> Dict[str, Any]:
        """Validates VCF header, checks reference assembly, and enforces variant ceiling."""
        val_info = validate_vcf_header(vcf_path, user_assembly=user_assembly)
        
        # Fast streaming scan to reject oversized variant cohorts without buffering in RAM
        import gzip
        open_fn = gzip.open if vcf_path.endswith(".gz") else open
        variant_count = 0
        with open_fn(vcf_path, "rt", encoding="utf-8", errors="replace") as f:
            for line in f:
                if not line.startswith("#") and line.strip():
                    parts = line.strip().split("\t")
                    if len(parts) >= 5:
                        alts = parts[4].split(",")
                        variant_count += len(alts)
                    else:
                        variant_count += 1
                if variant_count > settings.MAX_VARIANTS_PER_RUN:
                    raise ValueError(
                        f"Variant limit exceeded: VCF contains more than {settings.MAX_VARIANTS_PER_RUN:,} variants. "
                        f"Maximum allowed per analysis is {settings.MAX_VARIANTS_PER_RUN:,}."
                    )
        val_info["variant_count"] = variant_count
        return val_info

    @staticmethod
    def process_analysis_vcf(run_id: str, vcf_path: str, output_dir: str, assembly: str = "GRCh38") -> Dict[str, Any]:
        """
        Executes end-to-end VCF inference and variant prioritization.
        Produces standardized ranked CSV and JSON outputs.
        """
        os.makedirs(output_dir, exist_ok=True)
        
        # 1. Validation
        val_info = validate_vcf_header(vcf_path, user_assembly=assembly)
        
        # 2. Parse records
        raw_df = parse_vcf_records(vcf_path)
        if len(raw_df) == 0:
            raise ValueError("VCF file contains no valid variant records.")
            
        if len(raw_df) > settings.MAX_VARIANTS_PER_RUN:
            raise ValueError(
                f"Variant limit exceeded: VCF contains {len(raw_df):,} variants. "
                f"Maximum allowed per analysis is {settings.MAX_VARIANTS_PER_RUN:,}."
            )
            
        # 3. Execute inference using core pipeline
        out_csv = run_vcf_inference(vcf_path, output_dir=output_dir, assembly=assembly)
        base_name = os.path.basename(vcf_path)
        if base_name.endswith(".vcf.gz"):
            base_name = base_name[:-7]
        elif base_name.endswith(".vcf"):
            base_name = base_name[:-4]
        else:
            base_name = os.path.splitext(base_name)[0]
        out_json = os.path.join(output_dir, f"{base_name}_prioritized.json")
        
        # 4. Extract summary metrics
        total_variants = len(raw_df)
        high_priority = 0
        if os.path.exists(out_json):
            with open(out_json, "r", encoding="utf-8") as f:
                data = json.load(f)
                candidates = data.get("ranked_candidates", [])
                total_variants = len(candidates)
                high_priority = sum(1 for c in candidates if c.get("prioritization_score", 0) >= 0.50)
                
        return {
            "run_id": run_id,
            "total_variants": total_variants,
            "high_priority_count": high_priority,
            "result_csv_path": out_csv,
            "result_json_path": out_json,
            "assembly": val_info["effective_assembly"],
            "cohort_type": val_info.get("cohort_type", "patient_cohort")
        }

    @staticmethod
    def load_ranked_results(result_json_path: str) -> Dict[str, Any]:
        if not os.path.exists(result_json_path):
            raise FileNotFoundError(f"Result file not found: {result_json_path}")
        with open(result_json_path, "r", encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def load_prioritized_results(result_json_path: str) -> list[Dict[str, Any]]:
        """Loads the list of prioritized candidate variant dictionaries."""
        data = InferenceService.load_ranked_results(result_json_path)
        return data.get("ranked_candidates", [])
