import time
from typing import Optional, List, Dict, Any
from backend.app.storage.database import get_connection

def create_analysis(run_id: str, filename: str, file_size_bytes: int, assembly: str = "GRCh38") -> Dict[str, Any]:
    created_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO analyses (run_id, filename, file_size_bytes, assembly, status, created_at)
        VALUES (?, ?, ?, ?, 'queued', ?)
    """, (run_id, filename, file_size_bytes, assembly, created_at))
    conn.commit()
    conn.close()
    return {
        "run_id": run_id,
        "filename": filename,
        "file_size_bytes": file_size_bytes,
        "assembly": assembly,
        "status": "queued",
        "created_at": created_at
    }

def update_analysis_status(
    run_id: str,
    status: str,
    error_message: Optional[str] = None,
    total_variants: int = 0,
    high_priority_count: int = 0,
    result_json_path: Optional[str] = None,
    result_csv_path: Optional[str] = None
):
    completed_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) if status in ("completed", "failed") else None
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE analyses
        SET status = ?,
            error_message = ?,
            total_variants = ?,
            high_priority_count = ?,
            completed_at = ?,
            result_json_path = ?,
            result_csv_path = ?
        WHERE run_id = ?
    """, (status, error_message, total_variants, high_priority_count, completed_at, result_json_path, result_csv_path, run_id))
    conn.commit()
    conn.close()

def get_analysis(run_id: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM analyses WHERE run_id = ?", (run_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None

def list_analyses(limit: int = 20, offset: int = 0) -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM analyses ORDER BY created_at DESC LIMIT ? OFFSET ?", (limit, offset))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def count_analyses() -> int:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM analyses")
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_dashboard_stats() -> Dict[str, int]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            COUNT(*) as total_runs,
            COALESCE(SUM(total_variants), 0) as total_variants_processed,
            COALESCE(SUM(high_priority_count), 0) as total_high_priority
        FROM analyses WHERE status = 'completed'
    """)
    row = cursor.fetchone()
    cursor.execute("SELECT COUNT(*) FROM analyses")
    all_runs = cursor.fetchone()[0]
    conn.close()
    return {
        "total_runs": all_runs,
        "completed_runs": row["total_runs"] if row else 0,
        "total_variants_processed": row["total_variants_processed"] if row else 0,
        "total_high_priority": row["total_high_priority"] if row else 0
    }
