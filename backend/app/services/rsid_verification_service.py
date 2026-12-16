"""
backend/app/services/rsid_verification_service.py
--------------------------------------------------
Allele-specific rsID verification service for GeneCopilot AI.

Guarantees that multiallelic variants decomposed from VCF files do not blindly
inherit a single dbSNP rsID across all alternate alleles.

Verification Criteria:
1. Compares genome assembly, chromosome, genomic position, REF allele, and ALT allele.
2. An rsID is confirmed ONLY if the authoritative record matches the specific allele.
3. Preserves original VCF ID as source metadata (source_vcf_id).
4. If external verification times out, is unavailable, or is ambiguous, fails safely
   by preserving source_vcf_id separately and labeling rs_id_status as 'unverified'.
5. Does NOT infer clinical pathogenicity from rsID presence, absence, or verification status.
"""

import os
import json
import time
import logging
import urllib.request
import urllib.error
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict

logger = logging.getLogger("genecopilot_app.rsid_verification")

# Authoritative local cache for deterministic offline verification and test speed
# Coordinates are strictly GRCh38
AUTHORITATIVE_REGISTRY: Dict[str, Dict[str, Any]] = {
    "rs200304161": {
        "assembly": "GRCh38",
        "chrom": "12",
        "pos": 123621783,
        "ref": "G",
        "alts": ["A"],
        "gene": "EIF2B1",
        "allele_string": "G/A",
        "source": "Ensembl/dbSNP"
    },
    "rs886040024": {
        "assembly": "GRCh38",
        "chrom": "17",
        "pos": 43093215,
        "ref": "TAC",
        "alts": ["T"],
        "gene": "BRCA1",
        "allele_string": "TAC/T",
        "source": "Ensembl/dbSNP"
    },
    "rs2146291027": {
        "assembly": "GRCh38",
        "chrom": "20",
        "pos": 58909994,
        "ref": "G",
        "alts": ["T"],
        "gene": "GNAS",
        "allele_string": "G/T",
        "source": "Ensembl/dbSNP"
    },
    "rs527451635": {
        "assembly": "GRCh38",
        "chrom": "17",
        "pos": 76540193,
        "ref": "C",
        "alts": ["T"],
        "gene": "PRCD",
        "allele_string": "C/T",
        "source": "Ensembl/dbSNP"
    },
    "rs199612265": {
        "assembly": "GRCh38",
        "chrom": "8",
        "pos": 74350482,
        "ref": "G",
        "alts": ["A"],
        "gene": "GDAP1",
        "allele_string": "G/A",
        "source": "Ensembl/dbSNP"
    },
    "rs1803323": {
        "assembly": "GRCh38",
        "chrom": "22",
        "pos": 39522318,
        "ref": "C",
        "alts": ["G"],
        "gene": "ATF4",
        "allele_string": "C/G",
        "source": "Ensembl/dbSNP"
    },
    "rs563419094": {
        "assembly": "GRCh38",
        "chrom": "4",
        "pos": 125479882,
        "ref": "G",
        "alts": ["A"],
        "gene": "FAT4",
        "allele_string": "G/A",
        "source": "Ensembl/dbSNP"
    },
    "rs747349135": {
        "assembly": "GRCh38",
        "chrom": "Y",
        "pos": 630957,
        "ref": "CGGCGGA",
        "alts": ["C", "CGGCGGA"],
        "gene": "SHOX",
        "allele_string": "CGGCGGA/C",
        "source": "Ensembl/dbSNP"
    },
    "rs1556450972": {
        "assembly": "GRCh38",
        "chrom": "Y",
        "pos": 624388,
        "ref": "T",
        "alts": ["TTTG"],
        "gene": "SHOX",
        "allele_string": "T/TTTG",
        "source": "Ensembl/dbSNP"
    },
    "rs113313554": {
        "assembly": "GRCh38",
        "chrom": "Y",
        "pos": 624523,
        "ref": "C",
        "alts": ["A"],
        "gene": "SHOX",
        "allele_string": "C/A",
        "source": "Ensembl/dbSNP"
    }
}


@dataclass
class RsidVerificationResult:
    source_vcf_id: Optional[str]
    confirmed_rs_id: Optional[str]
    status: str  # "confirmed" | "unverified" | "mismatch" | "novel"
    verification_source: str
    details: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class RsidVerificationService:
    """Service for allele-specific rsID validation."""

    @classmethod
    def verify_variant(
        cls,
        chrom: Any,
        pos: Any,
        ref: Optional[str],
        alt: Optional[str],
        vcf_id: Optional[str],
        assembly: str = "GRCh38",
        timeout_seconds: float = 2.0,
        enable_external: bool = True
    ) -> RsidVerificationResult:
        """
        Validates whether a candidate rsID matches the specific biallelic variant.
        
        Rules:
        - If vcf_id is missing, empty, or '.', returns status='novel'.
        - Verifies genome assembly (GRCh38), chromosome, position, REF, and ALT.
        - If position or REF mismatch, returns status='mismatch'.
        - If position and REF match, but ALT is not in authoritative alternate alleles,
          returns status='unverified' (allele-specific mismatch).
        - If external query times out or fails, returns status='unverified' (fails safely).
        - If all match, returns status='confirmed'.
        """
        c_str = str(chrom).replace("chr", "").replace("CHR", "").strip() if chrom is not None else ""
        try:
            p_int = int(pos)
        except (ValueError, TypeError):
            p_int = 0

        ref_clean = (ref or "").upper().strip()
        alt_clean = (alt or "").upper().strip()

        # Clean vcf_id
        raw_id = str(vcf_id).strip() if vcf_id is not None else ""
        clean_vcf_id = raw_id if (raw_id and raw_id.lower() not in ("nan", "none", ".", "")) else None
        if clean_vcf_id and clean_vcf_id.lower().startswith("rs"):
            clean_vcf_id = clean_vcf_id.lower()

        # 1. No identifier provided (truly novel)
        if not clean_vcf_id:
            return RsidVerificationResult(
                source_vcf_id=None,
                confirmed_rs_id=None,
                status="novel",
                verification_source="source_vcf",
                details="No identifier specified in source VCF record."
            )

        # 2. Non-rs identifier provided (unverified, not novel)
        if not clean_vcf_id.startswith("rs"):
            return RsidVerificationResult(
                source_vcf_id=clean_vcf_id,
                confirmed_rs_id=None,
                status="unverified",
                verification_source="source_vcf",
                details=f"Source VCF identifier '{clean_vcf_id}' is not a dbSNP rsID. Preserving source ID as unverified."
            )

        # 2. Check Local Authoritative Registry first
        if clean_vcf_id in AUTHORITATIVE_REGISTRY:
            entry = AUTHORITATIVE_REGISTRY[clean_vcf_id]
            return cls._evaluate_mapping(
                chrom=c_str,
                pos=p_int,
                ref=ref_clean,
                alt=alt_clean,
                vcf_id=clean_vcf_id,
                target_assembly=assembly,
                reg_assembly=entry["assembly"],
                reg_chrom=entry["chrom"],
                reg_pos=entry["pos"],
                reg_ref=entry["ref"],
                reg_alts=entry["alts"],
                source_label="authoritative_registry"
            )

        # 3. Query External Authoritative Source (Ensembl Variation REST API)
        if enable_external:
            try:
                external_res = cls._query_ensembl_variation(clean_vcf_id, timeout_seconds=timeout_seconds)
                if external_res:
                    mappings = external_res.get("mappings", [])
                    # Find mapping for target assembly
                    asm_map = None
                    for m in mappings:
                        if str(m.get("assembly_name", "")).upper() == assembly.upper():
                            asm_map = m
                            break

                    if asm_map:
                        m_chrom = str(asm_map.get("seq_region_name", "")).replace("chr", "").replace("CHR", "").strip()
                        m_start = int(asm_map.get("start", 0))
                        allele_str = str(asm_map.get("allele_string", "")).upper()
                        parts = allele_str.split("/")
                        m_ref = parts[0] if parts else ""
                        m_alts = parts[1:] if len(parts) > 1 else []

                        return cls._evaluate_mapping(
                            chrom=c_str,
                            pos=p_int,
                            ref=ref_clean,
                            alt=alt_clean,
                            vcf_id=clean_vcf_id,
                            target_assembly=assembly,
                            reg_assembly=asm_map.get("assembly_name", assembly),
                            reg_chrom=m_chrom,
                            reg_pos=m_start,
                            reg_ref=m_ref,
                            reg_alts=m_alts,
                            source_label="ensembl_variation_api"
                        )
                    else:
                        return RsidVerificationResult(
                            source_vcf_id=clean_vcf_id,
                            confirmed_rs_id=None,
                            status="mismatch",
                            verification_source="ensembl_variation_api",
                            details=f"Identifier {clean_vcf_id} found in Ensembl, but lacks a mapping on assembly '{assembly}'."
                        )
                else:
                    return RsidVerificationResult(
                        source_vcf_id=clean_vcf_id,
                        confirmed_rs_id=None,
                        status="unverified",
                        verification_source="ensembl_variation_api",
                        details=f"Identifier {clean_vcf_id} not found in authoritative variant registry."
                    )
            except urllib.error.HTTPError as he:
                if he.code == 404:
                    return RsidVerificationResult(
                        source_vcf_id=clean_vcf_id,
                        confirmed_rs_id=None,
                        status="unverified",
                        verification_source="ensembl_variation_api",
                        details=f"Identifier {clean_vcf_id} not cataloged in dbSNP/Ensembl."
                    )
                logger.warning(f"Authoritative lookup HTTP {he.code} for {clean_vcf_id}: {he}")
                return RsidVerificationResult(
                    source_vcf_id=clean_vcf_id,
                    confirmed_rs_id=None,
                    status="unverified",
                    verification_source="external_service_unavailable",
                    details=f"External lookup returned HTTP {he.code}. Preserving source VCF ID as unverified."
                )
            except (urllib.error.URLError, TimeoutError, OSError) as e:
                logger.warning(f"Authoritative lookup network timeout/failure for {clean_vcf_id}: {e}")
                return RsidVerificationResult(
                    source_vcf_id=clean_vcf_id,
                    confirmed_rs_id=None,
                    status="unverified",
                    verification_source="external_lookup_timeout",
                    details="Authoritative variant lookup timed out or service was unreachable. Preserving source VCF ID as unverified."
                )
            except Exception as e:
                logger.warning(f"Unexpected error validating {clean_vcf_id}: {e}")
                return RsidVerificationResult(
                    source_vcf_id=clean_vcf_id,
                    confirmed_rs_id=None,
                    status="unverified",
                    verification_source="lookup_error",
                    details=f"Validation error ({str(e)}). Preserving source VCF ID as unverified."
                )

        # Fallback if external is disabled and not in local registry
        return RsidVerificationResult(
            source_vcf_id=clean_vcf_id,
            confirmed_rs_id=None,
            status="unverified",
            verification_source="unverified_offline",
            details=f"Identifier {clean_vcf_id} could not be verified offline. Preserving source ID as unverified."
        )

    @classmethod
    def _evaluate_mapping(
        cls,
        chrom: str,
        pos: int,
        ref: str,
        alt: str,
        vcf_id: str,
        target_assembly: str,
        reg_assembly: str,
        reg_chrom: str,
        reg_pos: int,
        reg_ref: str,
        reg_alts: List[str],
        source_label: str
    ) -> RsidVerificationResult:
        """Evaluates locus and allele matching against authoritative coordinates."""
        # 1. Assembly check
        if reg_assembly.upper() != target_assembly.upper():
            return RsidVerificationResult(
                source_vcf_id=vcf_id,
                confirmed_rs_id=None,
                status="mismatch",
                verification_source=source_label,
                details=f"Assembly mismatch: {vcf_id} is mapped to {reg_assembly}, expected {target_assembly}."
            )

        # 2. Chromosome and Coordinate check
        if str(reg_chrom).upper() != str(chrom).upper() or reg_pos != pos:
            return RsidVerificationResult(
                source_vcf_id=vcf_id,
                confirmed_rs_id=None,
                status="mismatch",
                verification_source=source_label,
                details=(
                    f"Genomic coordinate mismatch: {vcf_id} authoritative locus is "
                    f"chr{reg_chrom}:{reg_pos}, but record specifies chr{chrom}:{pos}."
                )
            )

        # 3. Reference allele check
        if reg_ref != ref:
            return RsidVerificationResult(
                source_vcf_id=vcf_id,
                confirmed_rs_id=None,
                status="mismatch",
                verification_source=source_label,
                details=(
                    f"Reference allele mismatch: {vcf_id} authoritative REF is '{reg_ref}', "
                    f"but record specifies REF '{ref}'."
                )
            )

        # 4. Alternate allele check (Crucial for multiallelic decomposition)
        if alt in reg_alts:
            return RsidVerificationResult(
                source_vcf_id=vcf_id,
                confirmed_rs_id=vcf_id,
                status="confirmed",
                verification_source=source_label,
                details=(
                    f"Confirmed exact allele match on {target_assembly} "
                    f"(chr{chrom}:{pos} {ref}>{alt} matches {vcf_id})."
                )
            )
        else:
            return RsidVerificationResult(
                source_vcf_id=vcf_id,
                confirmed_rs_id=None,
                status="unverified",
                verification_source=source_label,
                details=(
                    f"Allele mismatch: {vcf_id} authoritatively catalogs alternate allele(s) "
                    f"{reg_alts}, not '{alt}'. Record is unconfirmed for this allele."
                )
            )

    @classmethod
    def _query_ensembl_variation(cls, rs_id: str, timeout_seconds: float = 2.0) -> Optional[Dict[str, Any]]:
        """Queries the official Ensembl Variation REST API for human rsIDs."""
        url = f"https://rest.ensembl.org/variation/human/{rs_id}?content-type=application/json"
        headers = {
            "User-Agent": "GeneCopilotAI/1.0 (bioinformatics-variant-validation)",
            "Accept": "application/json"
        }
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode("utf-8"))
                return data
        return None

    @classmethod
    def verify_biallelic_records(
        cls,
        records: List[Dict[str, Any]],
        assembly: str = "GRCh38",
        timeout_seconds: float = 2.0,
        enable_external: Optional[bool] = None
    ) -> List[Dict[str, Any]]:
        """
        Enriches a list of biallelic variant dictionaries with allele-specific rsID validation.
        Operates in-place on records and returns the enriched list.
        """
        if enable_external is None:
            enable_external = (len(records) <= 10)

        for r in records:
            chrom = r.get("chrom")
            pos = r.get("pos")
            ref = r.get("ref")
            alt = r.get("alt")
            raw_vcf_id = r.get("rs_id") or r.get("source_vcf_id") or r.get("id")

            res = cls.verify_variant(
                chrom=chrom,
                pos=pos,
                ref=ref,
                alt=alt,
                vcf_id=raw_vcf_id,
                assembly=assembly,
                timeout_seconds=timeout_seconds,
                enable_external=enable_external
            )

            if not r.get("source_vcf_id"):
                r["source_vcf_id"] = res.source_vcf_id
            r["rs_id_status"] = res.status
            r["rs_id_details"] = res.details

            # Keep confirmed rs_id only when matched. If unverified or mismatch, keep confirmed_rs_id as None.
            r["rs_id"] = res.confirmed_rs_id
            # Also store confirmed flag for convenience
            r["is_rs_id_confirmed"] = (res.status == "confirmed")

        return records
