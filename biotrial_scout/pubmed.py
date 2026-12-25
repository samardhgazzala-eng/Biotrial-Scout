"""PubMed: find recent article IDs (esearch), then fetch short records (efetch)."""
import xml.etree.ElementTree as ET

import requests

from . import config


def fetch(query, max_results):
    found = requests.get(f"{config.PUBMED_URL}/esearch.fcgi", timeout=config.TIMEOUT, params={
        "db": "pubmed", "term": query, "retmax": max_results, "sort": "pub_date", "retmode": "json"})
    found.raise_for_status()
    pmids = found.json()["esearchresult"]["idlist"]
    if not pmids:
        return []
    fetched = requests.get(f"{config.PUBMED_URL}/efetch.fcgi", timeout=config.TIMEOUT, params={
        "db": "pubmed", "id": ",".join(pmids), "retmode": "xml"})
    fetched.raise_for_status()
    return parse(fetched.content)


def parse(xml_bytes):
    """Keep only PMID, year, title and abstract; drop everything else."""
    records = []
    for article in ET.fromstring(xml_bytes).iter("PubmedArticle"):
        year = article.findtext(".//PubDate/Year") or (article.findtext(".//PubDate/MedlineDate") or "")[:4]
        records.append({
            "source": "PubMed",
            "id": f"PMID:{article.findtext('.//PMID', '')}",
            "year": year,
            "title": _text(article.find(".//ArticleTitle")),
            "text": " ".join(_text(part) for part in article.iter("AbstractText")),
        })
    return records


def _text(element):
    return " ".join("".join(element.itertext()).split()) if element is not None else ""
