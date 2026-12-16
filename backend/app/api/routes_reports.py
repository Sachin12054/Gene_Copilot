import os
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse, Response
from backend.app.storage.repository import get_analysis
from backend.app.services.inference_service import InferenceService
from backend.app.services.report_service import ReportService

router = APIRouter(prefix="/analyses/{run_id}/report", tags=["Reports"])

@router.get("")
def export_analysis_report(
    run_id: str,
    format: str = Query("csv", pattern="^(csv|json|html)$")
):
    safe_run_id = os.path.basename(run_id)
    record = get_analysis(safe_run_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Analysis run '{safe_run_id}' not found.")
        
    if record["status"] != "completed":
        raise HTTPException(status_code=400, detail=f"Report unavailable: run status is '{record['status']}'.")
        
    result_json = record.get("result_json_path")
    result_csv = record.get("result_csv_path")
    
    if format == "csv":
        if not result_csv or not os.path.exists(result_csv):
            raise HTTPException(status_code=404, detail="CSV report not found on disk.")
        return FileResponse(
            path=result_csv,
            filename=f"{safe_run_id}_prioritized_variants.csv",
            media_type="text/csv"
        )
    elif format == "json":
        if not result_json or not os.path.exists(result_json):
            raise HTTPException(status_code=404, detail="JSON report not found on disk.")
        return FileResponse(
            path=result_json,
            filename=f"{safe_run_id}_prioritized_variants.json",
            media_type="application/json"
        )
    elif format == "html":
        if not result_json or not os.path.exists(result_json):
            raise HTTPException(status_code=404, detail="Results not found on disk.")
        results_data = InferenceService.load_ranked_results(result_json)
        html_content = ReportService.generate_html_report(results_data, run_id=safe_run_id)
        return Response(
            content=html_content,
            media_type="text/html",
            headers={"Content-Disposition": f'inline; filename="{safe_run_id}_report.html"'}
        )
