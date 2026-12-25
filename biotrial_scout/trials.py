"""ClinicalTrials.gov (API v2): search studies and keep the key fields."""
import requests

from . import config


def fetch(query, max_results):
    response = requests.get(config.TRIALS_URL, timeout=config.TIMEOUT,
                            params={"query.term": query, "pageSize": max_results})
    response.raise_for_status()
    return parse(response.json())


def parse(data):
    """Keep ID, status, phase, condition, title and summary; drop everything else."""
    records = []
    for study in data.get("studies", []):
        protocol = study.get("protocolSection", {})
        ident = protocol.get("identificationModule", {})
        design = protocol.get("designModule", {})
        records.append({
            "source": "ClinicalTrials.gov",
            "id": ident.get("nctId", ""),
            "title": ident.get("briefTitle", ""),
            "status": protocol.get("statusModule", {}).get("overallStatus", "UNKNOWN"),
            "phase": ", ".join(design.get("phases", [])) or "N/A",
            "condition": ", ".join(protocol.get("conditionsModule", {}).get("conditions", [])[:3]),
            "text": protocol.get("descriptionModule", {}).get("briefSummary", ""),
        })
    return records
