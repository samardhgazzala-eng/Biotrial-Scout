"""Offline sample records for --demo. IDs and text are placeholders, not real studies."""

RECORDS = [
    {"source": "PubMed", "id": "PMID:00000001", "year": "2025",
     "title": "[FIXTURE] Weekly injectable agent and HbA1c in adults with type 2 diabetes",
     "text": "Sample abstract. Participants (n=120) received a weekly injection or placebo for 26 weeks. "
             "HbA1c fell 1.4% more in the treatment group. Open-label design; short follow-up."},
    {"source": "PubMed", "id": "PMID:00000002", "year": "2024",
     "title": "[FIXTURE] Long-term safety of an oral GLP-1 agent",
     "text": "Sample abstract. A 52-week safety review (n=800) found nausea in 12% of treated patients. "
             "No serious safety signal. Authors note industry funding."},
    {"source": "ClinicalTrials.gov", "id": "NCT00000001", "status": "RECRUITING", "phase": "PHASE3",
     "condition": "Type 2 Diabetes", "title": "[FIXTURE] Phase 3 weekly agent vs placebo",
     "text": "Sample summary. Randomized, double-blind comparison over 40 weeks."},
    {"source": "ClinicalTrials.gov", "id": "NCT00000002", "status": "COMPLETED", "phase": "PHASE2",
     "condition": "Type 2 Diabetes, Obesity", "title": "[FIXTURE] Dose-finding study of an oral agent",
     "text": "Sample summary. Three dose levels compared over 12 weeks."},
]
