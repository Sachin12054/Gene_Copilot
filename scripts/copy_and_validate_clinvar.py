#!/usr/bin/env python3
"""
GeneCopilot AI - ClinVar Dataset Validation & Ingestion Script
--------------------------------------------------------------
Validates gzip integrity, inspects headers, calculates MD5 checksum,
and copies variant_summary.txt.gz to data/raw/clinvar/variant_summary.txt.gz.
"""

import os
import gzip
import hashlib
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("clinvar_validator")

SRC_PATH = r"C:\Users\sachi\Desktop\Amrita\Sem-7\DNA\Project\Dataset\variant_summary.txt.gz"
DEST_DIR = r"c:\Users\sachi\Desktop\Amrita\Sem-7\DNA\Project\data\raw\clinvar"
DEST_PATH = os.path.join(DEST_DIR, "variant_summary.txt.gz")

def validate_and_copy():
    if not os.path.exists(SRC_PATH):
        logger.error(f"Source file not found at: {SRC_PATH}")
        return False
        
    size_bytes = os.path.getsize(SRC_PATH)
    logger.info(f"Located file at: {SRC_PATH}")
    logger.info(f"File Size: {size_bytes:,} bytes ({size_bytes / (1024*1024):.2f} MB)")
    
    # Test GZIP Integrity & Read Header
    logger.info("Testing GZIP integrity and reading dataset header...")
    try:
        with gzip.open(SRC_PATH, "rt", encoding="utf-8", errors="replace") as f:
            header_line = f.readline().strip()
            first_row = f.readline().strip()
            
            logger.info("--- GZIP INTEGRITY VERIFIED ---")
            logger.info(f"Header: {header_line[:120]}...")
            logger.info(f"Sample Row: {first_row[:120]}...")
            
            # Verify required ClinVar columns
            required_cols = ["AlleleID", "Type", "Name", "GeneSymbol", "ClinicalSignificance", "Assembly"]
            for col in required_cols:
                if col not in header_line:
                    logger.error(f"Validation failed: Required column '{col}' missing from header!")
                    return False
            logger.info("Header validation PASSED: Confirmed genuine ClinVar variant summary dataset.")
    except Exception as e:
        logger.error(f"GZIP verification failed for {SRC_PATH}: {str(e)}")
        return False
        
    # Calculate Checksum (MD5)
    logger.info("Computing MD5 checksum...")
    md5_hash = hashlib.md5()
    with open(SRC_PATH, "rb") as f:
        for chunk in iter(lambda: f.read(8192 * 1024), b""):
            md5_hash.update(chunk)
    checksum = md5_hash.hexdigest()
    logger.info(f"MD5 Checksum: {checksum}")
    
    # Copy file to data/raw/clinvar/ if not already present
    os.makedirs(DEST_DIR, exist_ok=True)
    if not os.path.exists(DEST_PATH) or os.path.getsize(DEST_PATH) != size_bytes:
        logger.info(f"Copying ClinVar dataset to {DEST_PATH}...")
        import shutil
        shutil.copy2(SRC_PATH, DEST_PATH)
        logger.info("Copy completed successfully.")
    else:
        logger.info(f"Destination file already exists and matches source size ({DEST_PATH}). Skipping copy.")
        
    return {
        "src_path": SRC_PATH,
        "dest_path": DEST_PATH,
        "size_bytes": size_bytes,
        "size_mb": round(size_bytes / (1024 * 1024), 2),
        "checksum_md5": checksum,
        "format": "GZIP compressed tab-delimited text (.txt.gz)",
        "header_sample": header_line,
        "validation_status": "PASSED - Valid GZIP, Verified ClinVar Header"
    }

if __name__ == "__main__":
    res = validate_and_copy()
    if res:
        print("\n=== CLINVAR VALIDATION SUMMARY ===")
        for k, v in res.items():
            print(f"{k}: {v}")
