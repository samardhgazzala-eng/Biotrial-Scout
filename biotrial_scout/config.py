"""Settings in one place. Lower the caps here to spend fewer tokens."""

DEFAULT_MODEL = "claude-haiku-5-5"
MAX_RESULTS = 5  # records per source (PubMed and trials) per query
MAX_CHARS = 1200  # longest abstract or summary sent to the LLM
TIMEOUT = 30  # seconds per web request
PUBMED_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
TRIALS_URL = "https://clinicaltrials.gov/api/v2/studies"
DISCLAIMER = "Educational research summary based on public data. Not medical advice."
