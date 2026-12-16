import json

with open("data/external/pubmed/pubmed_sample_results.json") as f:
    articles = json.load(f)

print(f"Total articles in pubmed_sample_results.json: {len(articles)}")
for i, art in enumerate(articles):
    print(f"\n--- Article {i+1} ---")
    print(f"PMID: {art.get('pmid')}")
    print(f"Title: {art.get('title')}")
    print(f"Journal: {art.get('journal')}")
    print(f"Year: {art.get('publication_year')}")
    print(f"DOI: {art.get('doi')}")
    print(f"URL: {art.get('pubmed_url')}")
    print(f"Query: {art.get('query')}")
    print(f"Abstract snippet: {(art.get('abstract') or '')[:150]}...")
