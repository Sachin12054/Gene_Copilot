import urllib.request
import os

url = "https://search.clinicalgenome.org/kb/gene-validity/download"
out_path = r"data\raw\clingen\gene_disease_validity.csv"
headers = {"User-Agent": "GeneCopilotAI/1.0 (Mozilla/5.0)"}

req = urllib.request.Request(url, headers=headers)
try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        content = resp.read()
        print(f"Downloaded {len(content):,} bytes from {url}")
        with open(out_path, "wb") as f:
            f.write(content)
        print("Saved to", out_path)
        with open(out_path, "rt", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
            print(f"Total lines in ClinGen file: {len(lines)}")
            for l in lines[:15]:
                print(l.strip()[:100])
except Exception as e:
    print("Download error:", e)
