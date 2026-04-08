"""
Standalone script to fetch PubMed abstracts for the RAG knowledge base.

Usage:
    python fetch_pubmed.py --query "Parkinson's Disease treatment" --max-results 100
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


def fetch_pmids(query: str, max_results: int) -> list[str]:
    resp = httpx.get(ESEARCH_URL, params={
        "db": "pubmed",
        "term": query,
        "retmax": max_results,
        "retmode": "json",
    })
    resp.raise_for_status()
    return resp.json()["esearchresult"]["idlist"]


def fetch_articles(pmids: list[str]) -> list[dict]:
    resp = httpx.get(EFETCH_URL, params={
        "db": "pubmed",
        "id": ",".join(pmids),
        "retmode": "xml",
    })
    resp.raise_for_status()

    root = ET.fromstring(resp.text)
    articles = []

    for article_elem in root.findall(".//PubmedArticle"):
        pmid = article_elem.findtext(".//PMID", default="")
        title = article_elem.findtext(".//ArticleTitle", default="")
        abstract = article_elem.findtext(".//AbstractText", default="")

        if title and abstract:
            articles.append({"pmid": pmid, "title": title, "abstract": abstract})

    return articles


def main():
    parser = argparse.ArgumentParser(description="Fetch PubMed abstracts")
    parser.add_argument("--query", default="Parkinson's Disease", help="Search query")
    parser.add_argument("--max-results", type=int, default=100, help="Max articles to fetch")
    parser.add_argument("--output", default=None, help="Output JSON file path")
    args = parser.parse_args()

    print(f"Searching PubMed for: {args.query}")
    pmids = fetch_pmids(args.query, args.max_results)
    print(f"Found {len(pmids)} articles")

    if not pmids:
        print("No results found.")
        sys.exit(0)

    print("Fetching article details...")
    articles = fetch_articles(pmids)
    print(f"Retrieved {len(articles)} articles with abstracts")

    output_path = Path(args.output) if args.output else OUTPUT_DIR / "pubmed_articles.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w") as f:
        json.dump(articles, f, indent=2)

    print(f"Saved to {output_path}")


if __name__ == "__main__":
    main()
