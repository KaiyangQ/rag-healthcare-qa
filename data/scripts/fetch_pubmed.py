"""
Fetch PubMed abstracts for the RAG knowledge base.

Usage:
    python fetch_pubmed.py                          # Default PD queries
    python fetch_pubmed.py --query "custom query"   # Single custom query
    python fetch_pubmed.py --max-results 200        # More results per query
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import httpx

ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
OUTPUT_DIR = Path(__file__).parent.parent / "raw"

DEFAULT_QUERIES = [
    "Parkinson's Disease treatment",
    "Parkinson's Disease diagnosis biomarkers",
    "Parkinson's Disease pathophysiology dopamine",
    "Parkinson's Disease deep brain stimulation",
    "Parkinson's Disease gene therapy",
    "Parkinson's Disease rehabilitation exercise",
]


def fetch_pmids(query: str, max_results: int) -> list:
    resp = httpx.get(ESEARCH_URL, params={
        "db": "pubmed",
        "term": query,
        "retmax": max_results,
        "retmode": "json",
    }, timeout=30.0)
    resp.raise_for_status()
    return resp.json()["esearchresult"]["idlist"]


def fetch_articles(pmids: list) -> list:
    if not pmids:
        return []
    # Fetch in batches of 200 to avoid URL length limits
    all_articles = []
    for i in range(0, len(pmids), 200):
        batch = pmids[i:i + 200]
        resp = httpx.get(EFETCH_URL, params={
            "db": "pubmed",
            "id": ",".join(batch),
            "retmode": "xml",
        }, timeout=30.0)
        resp.raise_for_status()
        all_articles.extend(_parse_articles(resp.text))
    return all_articles


def _parse_articles(xml_text: str) -> list:
    root = ET.fromstring(xml_text)
    articles = []
    for article_elem in root.findall(".//PubmedArticle"):
        pmid = article_elem.findtext(".//PMID", default="")
        title = article_elem.findtext(".//ArticleTitle", default="")

        # Handle structured abstracts (multiple AbstractText elements)
        abstract_parts = []
        for abs_elem in article_elem.findall(".//AbstractText"):
            label = abs_elem.get("Label", "")
            text = abs_elem.text or ""
            if label:
                abstract_parts.append(f"{label}: {text}")
            else:
                abstract_parts.append(text)
        abstract = " ".join(abstract_parts)

        if title and abstract:
            articles.append({"pmid": pmid, "title": title, "abstract": abstract})
    return articles


def main():
    parser = argparse.ArgumentParser(description="Fetch PubMed abstracts")
    parser.add_argument("--query", default=None, help="Single search query (overrides defaults)")
    parser.add_argument("--max-results", type=int, default=100, help="Max articles per query")
    parser.add_argument("--output", default=None, help="Output JSON file path")
    args = parser.parse_args()

    queries = [args.query] if args.query else DEFAULT_QUERIES
    seen_pmids = set()
    all_articles = []

    for query in queries:
        print(f"\nSearching: {query}")
        pmids = fetch_pmids(query, args.max_results)
        new_pmids = [p for p in pmids if p not in seen_pmids]
        seen_pmids.update(new_pmids)
        print(f"  Found {len(pmids)} results, {len(new_pmids)} new")

        if new_pmids:
            articles = fetch_articles(new_pmids)
            all_articles.extend(articles)
            print(f"  Retrieved {len(articles)} articles with abstracts")

    print(f"\nTotal: {len(all_articles)} unique articles")

    output_path = Path(args.output) if args.output else OUTPUT_DIR / "pubmed_articles.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w") as f:
        json.dump(all_articles, f, indent=2)

    print(f"Saved to {output_path}")


if __name__ == "__main__":
    main()
