import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET

url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=42847947&retmode=xml"
req = urllib.request.Request(url, headers={"User-Agent": "GeneCopilotAI/1.0"})
try:
    with urllib.request.urlopen(req, timeout=15) as resp:
        xml_data = resp.read()
        root = ET.fromstring(xml_data)
        for article in root.findall(".//PubmedArticle"):
            pmid = article.find(".//MedlineCitation/PMID").text
            title = article.find(".//ArticleTitle").text
            abstract_texts = [elem.text for elem in article.findall(".//Abstract/AbstractText") if elem.text]
            abstract = " ".join(abstract_texts) if abstract_texts else "No abstract available"
            print(f"PMID: {pmid}")
            print(f"Title: {title}")
            print(f"Abstract preview: {abstract[:200]}...")
except Exception as e:
    print("EFetch test error:", e)
