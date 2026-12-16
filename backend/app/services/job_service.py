import os
import logging
from concurrent.futures import ThreadPoolExecutor
from backend.app.config import settings
from backend.app.storage.repository import update_analysis_status
from backend.app.services.inference_service import InferenceService

logger = logging.getLogger("job_service")
executor = ThreadPoolExecutor(max_workers=2)

def execute_analysis_task(run_id: str, vcf_path: str, output_dir: str, assembly: str = "GRCh38"):
    try:
        logger.info(f"[{run_id}] Starting background analysis for {vcf_path}...")
        update_analysis_status(run_id=run_id, status="processing")
        
        result = InferenceService.process_analysis_vcf(
            run_id=run_id,
            vcf_path=vcf_path,
            output_dir=output_dir,
            assembly=assembly
        )
        
        update_analysis_status(
            run_id=run_id,
            status="completed",
            total_variants=result["total_variants"],
            high_priority_count=result["high_priority_count"],
            result_json_path=result["result_json_path"],
            result_csv_path=result["result_csv_path"]
        )
        logger.info(f"[{run_id}] Analysis completed successfully! {result['total_variants']} variants scored.")
    except Exception as e:
        logger.error(f"[{run_id}] Analysis failed: {str(e)}", exc_info=True)
        update_analysis_status(
            run_id=run_id,
            status="failed",
            error_message=str(e)
        )

def submit_analysis_job(run_id: str, vcf_path: str, output_dir: str, assembly: str = "GRCh38"):
    executor.submit(execute_analysis_task, run_id, vcf_path, output_dir, assembly)
