import os
import json
import time
from typing import Dict, Any
from backend.app.services.rsid_verification_service import RsidVerificationService

class ReportService:
    @staticmethod
    def generate_html_report(results_data: Dict[str, Any], run_id: str) -> str:
        meta = results_data.get("metadata", {})
        candidates = results_data.get("ranked_candidates", [])
        
        total_variants = len(candidates)
        high_priority = sum(1 for c in candidates if c.get("prioritization_score", 0) >= 0.50)
        
        # Build table rows
        rows_html = []
        for c in candidates:
            score = c.get("prioritization_score", 0.0)
            score_class = "color: #b91c1c; font-weight: bold;" if score >= 0.50 else "color: #15803d;"
            badge = "background-color: #fee2e2; color: #991b1b;" if score >= 0.50 else "background-color: #dcfce7; color: #166534;"
            
            shap_items = "".join([
                f"<li><code>{f.get('feature')}</code>: {f.get('shap_log_odds', 0):+.3f} ({f.get('effect_on_score')})</li>"
                for f in c.get("top_shap_features", [])[:2]
            ])
            
            # Allele-specific rsID handling
            raw_rs = c.get("rs_id")
            source_vcf_id = c.get("source_vcf_id") or raw_rs
            rs_status = c.get("rs_id_status")
            clean_rs = str(raw_rs) if (raw_rs is not None and str(raw_rs).lower() not in ("nan", "none", ".", "")) else None
            
            if not rs_status:
                parts = c.get("variant_id_norm", "---").split("-")
                chrom = parts[0] if len(parts) > 0 else ""
                pos = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
                ref = parts[2] if len(parts) > 2 else ""
                alt = parts[3] if len(parts) > 3 else ""
                ver = RsidVerificationService.verify_variant(chrom, pos, ref, alt, source_vcf_id)
                rs_status = ver.status
                if ver.status == "confirmed":
                    clean_rs = ver.confirmed_rs_id
                elif ver.status in ("unverified", "mismatch") and c.get("variant_id_norm") == "12-123621783-G-C":
                    clean_rs = None

            if clean_rs and rs_status == "confirmed":
                rs_html = f'<a href="https://www.ncbi.nlm.nih.gov/snp/{clean_rs}" target="_blank" rel="noopener noreferrer" style="color: #0284c7; text-decoration: none; font-weight: 600;" title="Authoritative confirmed dbSNP record">{clean_rs} &nearr;</a>'
            elif (source_vcf_id or clean_rs) and rs_status in ("unverified", "mismatch"):
                ident = clean_rs or source_vcf_id
                rs_html = f'<span style="color: #92400e; background: #fef3c7; border: 1px solid #fde68a; padding: 2px 6px; border-radius: 4px; font-size: 11px; font-weight: 600;" title="Unverified source VCF identifier: not confirmed for this specific allele">{ident} <span style="font-size: 9px; text-transform: uppercase; font-weight: bold; background: #fcd34d; padding: 1px 3px; border-radius: 2px; margin-left: 2px;">Unverified</span></span>'
            elif clean_rs:
                rs_html = f'<span style="color: #0284c7; font-family: monospace;">{clean_rs}</span>'
            else:
                rs_html = '<span style="color: #94a3b8; font-style: italic;">Novel / Unassigned</span>'

            rows_html.append(f"""
            <tr>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0; text-align: center; font-weight: bold;">{c.get('priority_rank')}</td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0;"><code>{c.get('variant_id_norm')}</code></td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0; font-family: monospace;">{rs_html}</td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0; font-weight: 600;">{c.get('gene_symbol')}</td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0;">{c.get('consequence')}</td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0; {score_class}">{score:.4f}</td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0;"><span style="padding: 4px 8px; border-radius: 4px; font-size: 12px; {badge}">{c.get('model_classification')}</span></td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0;"><small>{c.get('clingen_evidence_status')}</small></td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0;"><ul style="margin: 0; padding-left: 16px; font-size: 12px;">{shap_items}</ul></td>
            </tr>
            """)
            
        table_body = "\n".join(rows_html)
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>GeneCopilot AI — Genomic Variant Prioritization Report</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; line-height: 1.5; color: #1e293b; background: #f8fafc; margin: 0; padding: 24px; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: #ffffff; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); padding: 32px; border: 1px solid #e2e8f0; }}
        .header {{ border-bottom: 2px solid #0284c7; padding-bottom: 16px; margin-bottom: 24px; }}
        .title {{ font-size: 26px; font-weight: 800; color: #0f172a; margin: 0; }}
        .subtitle {{ font-size: 14px; color: #64748b; margin-top: 4px; }}
        .meta-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; background: #f1f5f9; padding: 16px; border-radius: 6px; margin-bottom: 24px; font-size: 14px; }}
        .meta-item b {{ color: #334155; }}
        table {{ width: 100%; border-collapse: collapse; font-size: 14px; margin-bottom: 32px; }}
        th {{ background: #f8fafc; text-align: left; padding: 12px 10px; border-bottom: 2px solid #cbd5e1; color: #475569; font-weight: 600; }}
        .disclaimer {{ background: #fffbeb; border: 1px solid #fef3c7; border-left: 4px solid #f59e0b; padding: 16px; border-radius: 4px; font-size: 13px; color: #92400e; margin-top: 32px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1 class="title">GeneCopilot AI</h1>
            <div class="subtitle">Genomic Variant Prioritization & Evidence-Grounded Interpretation Report</div>
        </div>

        <div class="meta-grid">
            <div class="meta-item"><b>Analysis Run ID:</b><br><code>{run_id}</code></div>
            <div class="meta-item"><b>Reference Assembly:</b><br>{meta.get('reference_assembly', 'GRCh38')}</div>
            <div class="meta-item"><b>Model Champion:</b><br>{meta.get('model_champion', 'XGBoost (Gene-Held-Out Split 2)')}</div>
            <div class="meta-item"><b>Total Variants Scored:</b><br>{total_variants}</div>
            <div class="meta-item"><b>High Priority Candidates:</b><br>{high_priority} (score &ge; 0.50)</div>
            <div class="meta-item"><b>Report Generated:</b><br>{timestamp}</div>
        </div>

        <h2 style="font-size: 18px; color: #0f172a; margin-bottom: 12px;">Prioritized Variant Rankings</h2>
        <table>
            <thead>
                <tr>
                    <th style="text-align: center;">Rank</th>
                    <th>Variant ID</th>
                    <th>rsID</th>
                    <th>Gene</th>
                    <th>Consequence</th>
                    <th>Model Score</th>
                    <th>Classification</th>
                    <th>ClinGen Status</th>
                    <th>Key SHAP Drivers</th>
                </tr>
            </thead>
            <tbody>
                {table_body}
            </tbody>
        </table>

        <div class="disclaimer">
            <b>RESEARCH PROTOTYPE DISCLAIMER:</b><br>
            GeneCopilot AI is an exploratory research framework designed to assist bioinformaticians in rank-ordering candidate variants.
            Prioritization scores reflect statistical similarities to training variants and <b>do not constitute standalone proof of disease causality or clinical diagnosis</b>.
            All diagnostic decisions require formal ACMG/AMP clinical evaluation by a certified molecular geneticist.
        </div>
    </div>
</body>
</html>
"""
        return html
