"""No-AI summary: copies the most useful sentences from the retrieved text. No API key, no cost."""
import re

RESULT_WORDS = re.compile(r"\b(reduc|increas|improv|associat|signific|compared|versus|higher|lower|"
                          r"found|showed|efficac|safe|survival|outcome|result)\w*", re.I)
LIMIT_WORDS = re.compile(r"\b(limitation|limited by|small (sample|number)|underpowered|bias|cannot|unclear|"
                         r"preliminary|retrospective|lack of|open-label|single[- ]cent|may not generali[sz]\w*|"
                         r"further (research|studies|work))", re.I)
METHODS = re.compile(r"\b(we (searched|conducted|reviewed|included|enrolled|performed|aimed|sought)|"
                     r"was (conducted|analy[sz]ed|performed)|were (analy[sz]ed|included|randomi[sz]ed)|"
                     r"the (purpose|goal|aim|objective) of|this (study|trial) (will|aims|is designed)|"
                     r"to (report|describe|evaluate|investigate|assess|determine|examine|summari[sz]e)\b|"
                     r"using the (search|data|samples|cohort)|we (used|measured|examined|evaluated)\b)", re.I)
NUMBER = re.compile(r"\d")


def repair(text):
    """Fix text that was UTF-8 but got decoded as CP437, e.g. 'HIF-2╬▒' -> 'HIF-2α'."""
    def fix(match):
        try:
            return match.group(0).encode("cp437").decode("utf-8")
        except UnicodeError:
            return match.group(0)
    return re.sub(r"[^\x00-\x7f]+", fix, text)


def sentences(text):
    """Split into sentences, skipping fragments too short to be useful."""
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 25]


def _top(candidates, score, limit):
    return sorted(candidates, key=score, reverse=True)[:limit]


def findings(text, terms, limit):
    """Result sentences that are not methods; sentences naming the search terms rank first."""
    def has_term(s):
        return any(t in s.lower() for t in terms)

    def score(s):
        return len(RESULT_WORDS.findall(s)) + 2 * bool(NUMBER.search(s)) + 3 * sum(t in s.lower() for t in terms)

    candidates = [s for s in sentences(text)
                  if (RESULT_WORDS.search(s) or has_term(s)) and not METHODS.search(s)]
    return _top(candidates, score, limit)


def limitations(text, limit):
    """Sentences that state a limitation, not methods."""
    candidates = [s for s in sentences(text) if LIMIT_WORDS.search(s) and not METHODS.search(s)]
    return _top(candidates, lambda s: len(LIMIT_WORDS.findall(s)), limit)


def _cell(text):
    return text.replace("|", "/")


def summarize(query, records):
    """Same sections as the AI summary, built only from copied sentences."""
    terms = [w.lower() for w in re.findall(r"[A-Za-z0-9-]+", query) if len(w) >= 3]
    papers = [r for r in records if r["source"] == "PubMed"]
    trials = [r for r in records if r["source"] != "PubMed"]
    lines = [f"# {query}: no-AI summary", "",
             "Sentences below are copied from the retrieved text, not written by an AI.", "",
             "## Key findings & interventions"]
    lines += [f"- {s} [{p['id']}]" for p in papers for s in findings(p["text"], terms, 2)]
    lines += ["", "## Notable clinical trials"]
    if trials:
        lines += ["| NCT ID | Status | Phase | Condition | Title |", "|---|---|---|---|---|"]
        lines += [f"| {t['id']} | {t['status']} | {t['phase']} | {_cell(t['condition'])} | {_cell(t['title'])} |"
                  for t in trials]
    else:
        lines.append("- No trials found.")
    limits = [f"- {s} [{p['id']}]" for p in papers for s in limitations(p["text"], 1)]
    lines += ["", "## Limitations or conflicting evidence"]
    lines += limits[:6] or ["- None of these abstracts state a limitation. Check the full paper."]
    lines += ["", "## Sources", ", ".join(r["id"] for r in records)]
    return "\n".join(lines)
