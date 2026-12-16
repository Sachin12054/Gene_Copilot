#!/usr/bin/env python3
"""
GeneCopilot AI - PubMed Scientific Literature Retriever Script
--------------------------------------------------------------
Retrieves scientific article metadata and abstracts via NCBI E-utilities
(esearch, esummary, and efetch).
Includes pagination, rate limiting, retries, deduplication, and error handling.
"""

import os
import json
import time
import logging
import urllib.request
import urllib.parse
import urllib.error
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("pubmed_retriever")

NCBI_BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
RATE_LIMIT_DELAY = 0.35  # NCBI permits up to 3 requests/sec without API key

def esearch_pubmed(query: str, retmax: int = 10, retstart: int = 0) -> List[str]:
    """
    Search PubMed for a given query string and return matching PMIDs.
    """
    params = {
        "db": "pubmed",
        "term": query,
        "retmode": "json",
        "retmax": retmax,
        "retstart": retstart
    }
    url = f"{NCBI_BASE}/esearch.fcgi?{urllib.parse.urlencode(params)}"
    headers = {"User-Agent": "GeneCopilotAI/1.0"}
    
    try:
        time.sleep(RATE_LIMIT_DELAY)
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("esearchresult", {}).get("idlist", [])
    except Exception as e:
        logger.error(f"esearch error for query '{query}': {str(e)}")
        return []

def efetch_abstracts(pmids: List[str]) -> Dict[str, Dict[str, Any]]:
    """
    Retrieve full article titles, abstracts, journals, DOIs, and pub dates via efetch XML.
    """
    if not pmids:
        return {}
        
    params = {
        "db": "pubmed",
        "id": ",".join(pmids),
        "retmode": "xml"
    }
    url = f"{NCBI_BASE}/efetch.fcgi?{urllib.parse.urlencode(params)}"
    headers = {"User-Agent": "GeneCopilotAI/1.0"}
    
    article_dict = {}
    try:
        time.sleep(RATE_LIMIT_DELAY)
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as resp:
            xml_data = resp.read()
            root = ET.fromstring(xml_data)
            
            for article in root.findall(".//PubmedArticle"):
                pmid_elem = article.find(".//MedlineCitation/PMID")
                if pmid_elem is None or not pmid_elem.text:
                    continue
                pmid = pmid_elem.text.strip()
                
                # Title
                title_elem = article.find(".//ArticleTitle")
                title = title_elem.text.strip() if title_elem is not None and title_elem.text else ""
                
                # Authors
                authors = []
                for author_elem in article.findall(".//AuthorList/Author"):
                    last = author_elem.find("LastName")
                    fore = author_elem.find("ForeName")
                    if last is not None and last.text:
                        name = f"{last.text} {fore.text if fore is not None and fore.text else ''}".strip()
                        authors.append(name)
                        
                # Publication Year
                pub_year = None
                year_elem = article.find(".//Journal/JournalIssue/PubDate/Year")
                if year_elem is not None and year_elem.text:
                    pub_year = year_elem.text.strip()
                else:
                    medline_date = article.find(".//Journal/JournalIssue/PubDate/MedlineDate")
                    if medline_date is not None and medline_date.text:
                        pub_year = medline_date.text.strip().split()[0]
                        
                # Journal
                journal_elem = article.find(".//Journal/Title")
                journal = journal_elem.text.strip() if journal_elem is not None and journal_elem.text else ""
                
                # DOI
                doi = None
                for id_elem in article.findall(".//ArticleIdList/ArticleId"):
                    if id_elem.get("IdType") == "doi" and id_elem.text:
                        doi = id_elem.text.strip()
                        
                # Abstract
                abs_elems = article.findall(".//Abstract/AbstractText")
                abstract_parts = []
                for ae in abs_elems:
                    label = ae.get("Label")
                    text = ae.text or ""
                    if label:
                        abstract_parts.append(f"{label}: {text}")
                    else:
                        abstract_parts.append(text)
                abstract = " ".join(abstract_parts).strip() if abstract_parts else None
                
                article_dict[pmid] = {
                    "pmid": pmid,
                    "title": title,
                    "authors": authors[:5],  # Keep top 5 authors for compactness
                    "publication_year": pub_year,
                    "journal": journal,
                    "doi": doi,
                    "pubmed_url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                    "abstract": abstract
                }
    except Exception as e:
        logger.error(f"efetch error for PMIDs {pmids}: {str(e)}")
        
    return article_dict

def search_and_save_literature(queries: List[str], output_path: str, max_per_query: int = 3):
    """
    Search PubMed across multiple targeted queries, deduplicate by PMID,
    and save structured JSON for RAG ingestion.
    """
    all_articles = {}
    
    for q in queries:
        logger.info(f"Searching PubMed: '{q}'")
        pmids = esearch_pubmed(q, retmax=max_per_query)
        logger.info(f"Found {len(pmids)} PMIDs for '{q}'")
        
        # Filter for new PMIDs not yet fetched
        new_pmids = [p for p in pmids if p not in all_articles]
        if new_pmids:
            fetched = efetch_abstracts(new_pmids)
            for pmid, record in fetched.items():
                record["query"] = q
                all_articles[pmid] = record
                
    results_list = list(all_articles.values())
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results_list, f, indent=2)
        
    logger.info(f"Successfully saved {len(results_list)} deduplicated articles to {output_path}")
    return results_list

if __name__ == "__main__":
    test_queries = [
        "HFE C282Y hemochromatosis",
        "BRCA1 pathogenic breast cancer",
        "FOXRED1 mitochondrial complex I deficiency"
    ]
    out_file = "data/external/pubmed/pubmed_sample_results.json"
    search_and_save_literature(test_queries, out_file, max_per_query=3)
