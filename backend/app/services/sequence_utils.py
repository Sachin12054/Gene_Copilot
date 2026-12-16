"""
backend/app/services/sequence_utils.py
--------------------------------------
Programmatic derivation of exact genomic sequence changes from REF and ALT alleles.
Prevents LLM hallucination and imprecise descriptions of indel events as substitutions.
"""

from typing import Dict, Any, Optional

TRANSITIONS = {("A", "G"), ("G", "A"), ("C", "T"), ("T", "C")}
CANONICAL_BASES = {"A", "C", "G", "T"}


def derive_genomic_sequence_change(
    chrom: Any,
    pos: Any,
    ref: Optional[str],
    alt: Optional[str]
) -> Dict[str, Any]:
    """
    Accurately derives the biological sequence mutation event from reference and alternate alleles.
    Preserves exact genomic coordinates on GRCh38.
    
    Examples:
    - REF: 'TAC', ALT: 'T' at pos 43093215 -> Deletion of 2 bp ('AC') at pos 43093216-43093217.
    - REF: 'G', ALT: 'T' at pos 58909994   -> Single nucleotide substitution G>T (transversion).
    - REF: 'C', ALT: 'T' at pos 76540193   -> Single nucleotide substitution C>T (transition).
    - REF: 'A', ALT: 'AGC' at pos 1000     -> Insertion of 2 bp ('GC') after pos 1000.
    """
    c_str = str(chrom).replace("chr", "").strip() if chrom is not None else ""
    p_int = int(pos) if (pos is not None and str(pos).isdigit()) else 0
    ref_clean = (ref or "").upper().strip()
    alt_clean = (alt or "").upper().strip()

    if not ref_clean or not alt_clean:
        return {
            "event_type": "unknown",
            "description": f"Uncharacterized sequence variant at chr{c_str}:{p_int}",
            "chrom": c_str,
            "pos": p_int,
            "ref": ref_clean,
            "alt": alt_clean,
            "change_length": 0
        }

    # 1. Single Nucleotide Variant / Substitution
    if len(ref_clean) == 1 and len(alt_clean) == 1:
        if ref_clean == alt_clean:
            return {
                "event_type": "identical",
                "description": f"Identical reference base '{ref_clean}' at chr{c_str}:{p_int} (no sequence change)",
                "chrom": c_str,
                "pos": p_int,
                "ref": ref_clean,
                "alt": alt_clean,
                "change_length": 0
            }
        pair = (ref_clean, alt_clean)
        if pair in TRANSITIONS:
            sub_type = "transition"
        elif ref_clean in CANONICAL_BASES and alt_clean in CANONICAL_BASES:
            sub_type = "transversion"
        else:
            sub_type = "substitution"
            
        return {
            "event_type": "single_nucleotide_substitution",
            "subtype": sub_type,
            "description": f"Single nucleotide substitution of {ref_clean} by {alt_clean} ({ref_clean}>{alt_clean} {sub_type}) at chr{c_str}:{p_int}",
            "chrom": c_str,
            "pos": p_int,
            "ref": ref_clean,
            "alt": alt_clean,
            "change_length": 1
        }

    # 2. Deletions (len(REF) > len(ALT))
    if len(ref_clean) > len(alt_clean):
        # VCF convention: leading base is shared (e.g., TAC > T)
        if alt_clean and ref_clean.startswith(alt_clean):
            del_seq = ref_clean[len(alt_clean):]
            del_len = len(del_seq)
            del_start = p_int + len(alt_clean)
            del_end = del_start + del_len - 1
            coord_label = f"pos {del_start}" if del_len == 1 else f"pos {del_start}-{del_end}"
            desc = (
                f"Deletion of {del_len} bp ('{del_seq}') relative to reference allele '{ref_clean}' "
                f"at chr{c_str}:{p_int} (genomic deletion of bases '{del_seq}' at {coord_label})"
            )
        else:
            del_len = len(ref_clean) - len(alt_clean)
            desc = (
                f"Deletion of {del_len} bp (net reduction from '{ref_clean}' to '{alt_clean}') "
                f"at chr{c_str}:{p_int}"
            )
        return {
            "event_type": "deletion",
            "description": desc,
            "chrom": c_str,
            "pos": p_int,
            "ref": ref_clean,
            "alt": alt_clean,
            "change_length": -del_len
        }

    # 3. Insertions (len(ALT) > len(REF))
    if len(alt_clean) > len(ref_clean):
        if ref_clean and alt_clean.startswith(ref_clean):
            ins_seq = alt_clean[len(ref_clean):]
            ins_len = len(ins_seq)
            desc = (
                f"Insertion of {ins_len} bp ('{ins_seq}') relative to reference allele '{ref_clean}' "
                f"at chr{c_str}:{p_int} (inserted after pos {p_int})"
            )
        else:
            ins_len = len(alt_clean) - len(ref_clean)
            desc = (
                f"Insertion of {ins_len} bp (net expansion from '{ref_clean}' to '{alt_clean}') "
                f"at chr{c_str}:{p_int}"
            )
        return {
            "event_type": "insertion",
            "description": desc,
            "chrom": c_str,
            "pos": p_int,
            "ref": ref_clean,
            "alt": alt_clean,
            "change_length": ins_len
        }

    # 4. Complex MNV / Equal length indels
    return {
        "event_type": "complex_substitution",
        "description": f"Multi-nucleotide substitution of '{ref_clean}' by '{alt_clean}' ({len(ref_clean)} bp) at chr{c_str}:{p_int}",
        "chrom": c_str,
        "pos": p_int,
        "ref": ref_clean,
        "alt": alt_clean,
        "change_length": len(ref_clean)
    }
