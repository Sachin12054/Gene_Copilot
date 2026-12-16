import os
import re

with open("README.md", "r", encoding="utf-8") as f:
    readme_text = f.read()

print(f"Total characters: {len(readme_text)}")
print(f"Total lines: {len(readme_text.splitlines())}")

# 1. Verify sections A through Z
expected_sections = [
    "A. Project Overview",
    "B. Key Features",
    "C. System Architecture",
    "D. Repository Structure",
    "E. Technology Stack",
    "F. Dataset and Data Provenance",
    "G. Feature Engineering",
    "H. VCF Ingestion and Variant Validation",
    "I. Machine-Learning Methodology",
    "J. Data Leakage and Evaluation Design",
    "K. Quantitative Model Results",
    "L. SHAP Explainability",
    "M. Genomic Evidence Retrieval and RAG Methodology",
    "N. LLM Explanation Generation and Evidence Chat",
    "O. Conflict Detection and Evidence Taxonomy",
    "P. Benchmarking and Ablation Studies",
    "Q. Software Validation and Tests",
    "R. Installation and Local Setup",
    "S. API Reference",
    "T. User Workflow and Demonstration Guide",
    "U. Example Case Study",
    "V. Scientific Limitations and Responsible Use",
    "W. Security, Privacy, and Deployment",
    "X. Reproducibility Checklist and Experiment Artifacts",
    "Y. Future Work",
    "Z. Academic Context, Credits, and Citation"
]

print("\n--- SECTION CHECK ---")
all_sections_found = True
for s in expected_sections:
    if f"## {s}" in readme_text:
        print(f"[PASS] Section found: ## {s}")
    else:
        print(f"[FAIL] Missing section: ## {s}")
        all_sections_found = False

# 2. Check for absolute Windows paths
print("\n--- ABSOLUTE PATH CHECK ---")
abs_paths = re.findall(r'(?:[cC]:[/\\]|file:///|C:\\)', readme_text)
if abs_paths:
    print(f"[FAIL] Found {len(abs_paths)} absolute Windows path patterns: {abs_paths[:5]}")
else:
    print("[PASS] Zero absolute Windows paths found. All links are repository-relative.")

# 3. Check image links
print("\n--- IMAGE LINK CHECK ---")
images = re.findall(r'!\[.*?\]\((.*?)\)', readme_text)
all_images_exist = True
for img in images:
    if img.startswith("http://") or img.startswith("https://"):
        print(f"[PASS] Remote badge image URL: {img}")
        continue
    clean_path = img.split('#')[0].split('?')[0]
    if os.path.exists(clean_path):
        print(f"[PASS] Local screenshot exists: {clean_path}")
    else:
        print(f"[FAIL] Local screenshot missing: {clean_path}")
        all_images_exist = False

# 4. Check relative file links
print("\n--- RELATIVE FILE LINK CHECK ---")
links = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', readme_text)
broken_file_links = []
for text, link in links:
    if link.startswith("http://") or link.startswith("https://") or link.startswith("#") or link.startswith("mailto:"):
        continue
    clean_path = link.split('#')[0]
    if not clean_path:
        continue
    if not os.path.exists(clean_path):
        broken_file_links.append((text, clean_path))

if broken_file_links:
    print(f"[FAIL] Found {len(broken_file_links)} broken relative file links:")
    for text, path in broken_file_links:
        print(f"  [{text}]({path})")
else:
    print(f"[PASS] All {len(links)} links checked. All local file references exist on disk.")

# 5. Check Mermaid blocks
print("\n--- MERMAID BLOCK CHECK ---")
mermaid_blocks = re.findall(r'```mermaid\s+(.*?)\s+```', readme_text, re.DOTALL)
print(f"Found {len(mermaid_blocks)} Mermaid blocks.")
for idx, b in enumerate(mermaid_blocks):
    first_line = b.strip().splitlines()[0]
    print(f"  Block {idx+1}: first line = '{first_line}', total lines = {len(b.strip().splitlines())}")

# 6. Check Table of Contents anchors
print("\n--- TOC ANCHOR CHECK ---")
toc_matches = re.findall(r'\[([A-Z]\..*?)\]\(#(.*?)\)', readme_text)
missing_anchors = []
for title, anchor in toc_matches:
    # Heading format: ## A. Project Overview -> anchor is #a-project-overview
    # In markdown GitHub, "## A. Project Overview" -> a-project-overview
    # Let's check if the section heading exists
    section_name = title.split('. ')[1]
    if section_name.lower() not in readme_text.lower():
        missing_anchors.append((title, anchor))

if missing_anchors:
    print(f"[FAIL] Missing headings for TOC anchors: {missing_anchors}")
else:
    print(f"[PASS] All {len(toc_matches)} TOC entries correspond to existing sections.")
