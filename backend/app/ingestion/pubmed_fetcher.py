import xml.etree.ElementTree as ET

import httpx

from app.config import settings

ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"


class PubMedFetcher:
    def __init__(self):
        self.email = settings.pubmed_email

    async def search(self, query: str, max_results: int = 50) -> list[dict]:
        """Search PubMed and return articles with titles and abstracts."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Step 1: Search for PMIDs
            search_params = {
                "db": "pubmed",
                "term": query,
                "retmax": max_results,
                "retmode": "json",
                "email": self.email,
            }
            search_resp = await client.get(ESEARCH_URL, params=search_params)
            search_resp.raise_for_status()
            pmids = search_resp.json()["esearchresult"]["idlist"]

            if not pmids:
                return []

            # Step 2: Fetch article details
            fetch_params = {
                "db": "pubmed",
                "id": ",".join(pmids),
                "retmode": "xml",
                "email": self.email,
            }
            fetch_resp = await client.get(EFETCH_URL, params=fetch_params)
            fetch_resp.raise_for_status()

            return self._parse_articles(fetch_resp.text)

    def _parse_articles(self, xml_text: str) -> list[dict]:
        """Parse PubMed XML response into structured articles."""
        root = ET.fromstring(xml_text)
        articles = []

        for article_elem in root.findall(".//PubmedArticle"):
            pmid_elem = article_elem.find(".//PMID")
            title_elem = article_elem.find(".//ArticleTitle")
            abstract_elem = article_elem.find(".//AbstractText")

            pmid = pmid_elem.text if pmid_elem is not None else ""
            title = title_elem.text if title_elem is not None else ""
            abstract = abstract_elem.text if abstract_elem is not None else ""

            if title and abstract:
                articles.append({"pmid": pmid, "title": title, "abstract": abstract})

        return articles
