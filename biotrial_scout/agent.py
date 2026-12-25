"""The workflow: retrieve -> extract evidence -> synthesize a summary."""
from anthropic import Anthropic

from . import config, extract, fixtures, pubmed, trials

EXTRACT_PROMPT = """You extract evidence from research records.
For each record, write at most 3 short bullets: the finding or intervention, with the record's ID in brackets.
Include limitations the record itself states. Use only the text given. No preamble."""

SYNTH_PROMPT = """You write a brief research overview from extracted evidence and a list of trials.
Use these headings, with short bullets:
## Key findings & interventions
## Notable clinical trials (table: NCT ID | status | phase | condition)
## Limitations or conflicting evidence
## Sources (every PMID and NCT ID used)
End every claim with its ID in brackets. If the evidence is thin, say so. No preamble."""


def retrieve(query, max_results):
    records = pubmed.fetch(query, max_results) + trials.fetch(query, max_results)
    for record in records:  # fix garbled characters once, for both the AI and no-AI paths
        for key in ("title", "text", "condition"):
            if key in record:
                record[key] = extract.repair(record[key])
    return records


def trim(text):
    """Cap a record's text so one long abstract can't inflate the token count."""
    text = " ".join(text.split())
    return text if len(text) <= config.MAX_CHARS else text[: config.MAX_CHARS] + "..."


def _head(record):
    if record["source"] == "PubMed":
        return f"[{record['id']}] {record['year']} | {record['title']}"
    return f"[{record['id']}] {record['status']} | {record['phase']} | {record['condition']} | {record['title']}"


def to_payload(records):
    """The only text the LLM sees: one header line and a trimmed body per record."""
    return "\n\n".join(f"{_head(r)}\n{trim(r['text'])}" for r in records)


def ask(client, model, system, content):
    response = client.messages.create(
        model=model,
        max_tokens=2500,  # room for the full overview; a cut-off answer is worse than a few extra tokens
        system=system,
        thinking={"type": "disabled"},  # Haiku 5.5 thinks by default; off keeps runs cheap
        messages=[{"role": "user", "content": content}],
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("The model declined this request.")
    return "".join(block.text for block in response.content if block.type == "text")


def run(query, max_results, model, client=None, demo=False, dry_run=False, no_ai=False):
    """Return (payload, summary). summary is None when no LLM call was made."""
    records = fixtures.RECORDS if demo else retrieve(query, max_results)
    if not records:
        return "", None
    payload = to_payload(records)
    if no_ai:  # no key needed: copied sentences only
        return payload, extract.summarize(query, records)
    if demo or dry_run:
        return payload, None

    client = client or Anthropic()
    evidence = ask(client, model, EXTRACT_PROMPT, payload)  # step 2: extraction
    heads = "\n".join(_head(r) for r in records if r["source"] != "PubMed")
    summary = ask(client, model, SYNTH_PROMPT,  # step 3: synthesis
                  f"Question: {query}\n\nTrials:\n{heads}\n\nEvidence:\n{evidence}")
    return payload, summary
