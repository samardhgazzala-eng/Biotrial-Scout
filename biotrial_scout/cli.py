"""Command line entry point: biotrial-scout "GLP-1 Type 2 Diabetes" [--demo | --dry-run]."""
import argparse
import sys

import requests
import truststore
from anthropic import AnthropicError

from . import agent, config

truststore.inject_into_ssl()  # use the Windows certificate store, so company/antivirus certificates work


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="biotrial-scout",
        description="Summarize public PubMed and ClinicalTrials.gov results. Educational use only.")
    parser.add_argument("query", help='disease, gene or drug, e.g. "BRCA1"')
    parser.add_argument("--max-results", type=int, default=config.MAX_RESULTS,
                        help="records per source, 1-10 (default: %(default)s)")
    parser.add_argument("--model", default=config.DEFAULT_MODEL)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--demo", action="store_true", help="offline sample data; no network, no LLM")
    mode.add_argument("--dry-run", action="store_true", help="real search, shows what would be sent; no LLM")
    mode.add_argument("--no-ai", action="store_true", help="no API key: copied sentences instead of an AI summary")
    args = parser.parse_args(argv)
    if not 1 <= args.max_results <= 10:
        parser.error("--max-results must be between 1 and 10")

    try:
        payload, summary = agent.run(args.query, args.max_results, args.model,
                                     demo=args.demo, dry_run=args.dry_run, no_ai=args.no_ai)
    except requests.RequestException as error:
        sys.exit(f"Could not reach PubMed or ClinicalTrials.gov: {error}")
    except AnthropicError as error:
        sys.exit(f"LLM call failed: {error}\nSign in with `ant auth login` or set ANTHROPIC_API_KEY, "
                 "or use --demo.")

    if not payload:
        sys.exit("No records found. Try broader terms.")
    if summary is None:
        label = "Demo (sample data, no LLM call)" if args.demo else "Dry run (no LLM call)"
        print(f"{label}. Text that would go to the LLM, about {len(payload) // 4} tokens:\n")
        print(payload)
    else:
        print(summary)
    print(f"\n{config.DISCLAIMER}")


if __name__ == "__main__":
    main()
