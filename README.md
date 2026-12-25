# Biotrial Scout

Searches public PubMed and ClinicalTrials.gov data for a disease, gene or drug, then returns a short, cited summary. It uses no patient data.

**Educational research only. Not medical advice.**

## Setup (Windows PowerShell)

```
cd biotrial-scout
python -m venv .venv
.venv\Scripts\activate
pip install -e .
```

To run live summaries, sign in with `ant auth login` or set `ANTHROPIC_API_KEY`. `--demo` and `--dry-run` need neither.

## Usage

```
biotrial-scout "GLP-1 Type 2 Diabetes" --demo       # sample data, no network, no LLM, zero cost
biotrial-scout "BRCA1" --dry-run                    # real search, shows what would be sent, no LLM
biotrial-scout "BRCA1"                              # full summary (two LLM calls)
biotrial-scout "BRCA1" --max-results 3              # fewer records, fewer tokens
```

## Try it on any gene

No key is needed for the no-AI mode, which copies the most relevant sentences from PubMed and ClinicalTrials.gov results:

```
biotrial-scout "EPAS1" --no-ai
biotrial-scout "TP53" --no-ai --max-results 10
```

For a written AI summary, sign in or set a key first:

```
biotrial-scout "EPAS1"
```

Summaries are for reading and research only. Check important facts against the original papers.

## Token controls

- At most 5 records per source by default (`--max-results`, up to 10).
- Each record keeps only its ID, year or status, title and abstract, cut to 1,200 characters.
- Two short LLM calls per run: extract evidence, then synthesize. The model defaults to `claude-haiku-5-5`. Change it in `config.py` or with `--model`.

Settings live in `biotrial_scout/config.py`. Run tests offline with `python -m unittest discover -s tests`.
