"""Offline tests: no network and no API calls."""
import unittest
from types import SimpleNamespace
from unittest import mock

from biotrial_scout import agent, config, extract, fixtures, pubmed, trials

PUBMED_XML = b"""<PubmedArticleSet><PubmedArticle><MedlineCitation>
<PMID>123</PMID><Article><ArticleTitle>Test &amp; title</ArticleTitle>
<Abstract><AbstractText Label="RESULTS">Drug X helped.</AbstractText></Abstract>
<Journal><JournalIssue><PubDate><Year>2024</Year></PubDate></JournalIssue></Journal>
</Article></MedlineCitation></PubmedArticle></PubmedArticleSet>"""

TRIALS_JSON = {"studies": [{"protocolSection": {
    "identificationModule": {"nctId": "NCT01", "briefTitle": "Trial A"},
    "statusModule": {"overallStatus": "COMPLETED"},
    "designModule": {"phases": ["PHASE3"]},
    "conditionsModule": {"conditions": ["Diabetes"]},
    "descriptionModule": {"briefSummary": "x" * 2000},
}}]}


def reply(text):
    """A fake API response with one text block."""
    return SimpleNamespace(stop_reason="end_turn", content=[SimpleNamespace(type="text", text=text)])


class ParseTests(unittest.TestCase):
    def test_pubmed_keeps_essentials(self):
        (record,) = pubmed.parse(PUBMED_XML)
        self.assertEqual((record["id"], record["year"]), ("PMID:123", "2024"))
        self.assertEqual(record["title"], "Test & title")
        self.assertIn("Drug X helped.", record["text"])

    def test_trials_keep_key_fields(self):
        (record,) = trials.parse(TRIALS_JSON)
        self.assertEqual((record["id"], record["status"], record["phase"]), ("NCT01", "COMPLETED", "PHASE3"))


class PipelineTests(unittest.TestCase):
    def test_long_text_is_capped(self):
        self.assertLessEqual(len(agent.trim("x" * 5000)), config.MAX_CHARS + 3)

    def test_demo_makes_no_llm_call(self):
        with mock.patch.object(agent, "Anthropic") as client:
            payload, summary = agent.run("GLP-1", 5, config.DEFAULT_MODEL, demo=True)
        client.assert_not_called()
        self.assertIsNone(summary)
        self.assertIn("PMID:00000001", payload)

    def test_live_path_makes_two_calls_with_the_chosen_model(self):
        fake = mock.MagicMock()
        fake.messages.create.side_effect = [reply("- [PMID:00000001] Lowered HbA1c."),
                                            reply("## Key findings & interventions\n- Lower HbA1c.")]
        with mock.patch.object(agent, "retrieve", return_value=fixtures.RECORDS):
            _, summary = agent.run("GLP-1", 5, "claude-haiku-5-5", client=fake)
        self.assertEqual(fake.messages.create.call_count, 2)
        self.assertEqual(fake.messages.create.call_args.kwargs["model"], "claude-haiku-5-5")
        self.assertIn("Key findings", summary)


class NoAiTests(unittest.TestCase):
    def test_summary_needs_no_client_and_every_bullet_has_an_id(self):
        with mock.patch.object(agent, "retrieve", return_value=fixtures.RECORDS), \
             mock.patch.object(agent, "Anthropic") as client:
            _, summary = agent.run("GLP-1", 5, config.DEFAULT_MODEL, no_ai=True)
        client.assert_not_called()
        self.assertIn("## Notable clinical trials", summary)
        self.assertIn("NCT00000001", summary)
        for line in summary.splitlines():
            if line.startswith("- ") and not line.startswith("- No "):
                self.assertRegex(line, r"\[(PMID|NCT)")


class ExtractTests(unittest.TestCase):
    def test_repairs_garbled_characters_and_keeps_clean_text(self):
        self.assertEqual(extract.repair("HIF-2╬▒"), "HIF-2α")
        self.assertEqual(extract.repair("plain é text"), "plain é text")

    def test_skips_methods_and_prefers_the_search_term(self):
        text = ("We searched five databases for trials of the drug. "
                "Other work covered many areas of biology. "
                "EPAS1 expression was higher in tumours than in normal tissue (p < 0.05). "
                "The sample was small, so the results are preliminary.")
        self.assertTrue(extract.findings(text, ["epas1"], 1)[0].startswith("EPAS1"))
        limits = extract.limitations(text, 3)
        self.assertEqual(len(limits), 1)
        self.assertIn("preliminary", limits[0])


if __name__ == "__main__":
    unittest.main()
