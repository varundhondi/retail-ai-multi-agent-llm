"""
Unit tests for LLM Response Parser, Output Validator, Hallucination Guard, and Recommendation Engine.
"""

import unittest
from app.llm.parser import ResponseParser, OutputValidator, ParsedExecutiveSummary
from app.llm.validation import EvidenceRegistry, HallucinationGuard, ConfidenceValidator
from app.llm.exceptions import LLMGroundingValidationError


class TestLLMPipeline(unittest.TestCase):
    """Test suite for LLM parser, validation, and hallucination guard."""

    def setUp(self):
        self.registry = EvidenceRegistry()
        self.registry.register_evidence("ev-001", "sales_vs_promo_corr", 0.84, "DataAnalystAgent", dataset_id="ds-1", workflow_id="wf-1")
        self.registry.register_evidence("ev-002", "promo_multiplier", 2.1, "BusinessAnalystAgent", dataset_id="ds-1", workflow_id="wf-1")

    def test_json_parser(self):
        json_str = '{"dataset_name":"test.csv","summary_narrative":"Sales correlation r=0.84 with 2.1x lift.","confidence_score":0.952,"recommendations":[{"title":"Reallocate Promo Budget","description":"Shift 25% budget to Store #4.","expected_impact":"+22.4% Revenue","priority":"HIGH","owner":"BusinessAnalystAgent","supporting_evidence":"Correlation r=0.84"}]}'
        parsed = ResponseParser.parse_model(json_str, ParsedExecutiveSummary)
        self.assertEqual(parsed.dataset_name, "test.csv")
        self.assertEqual(len(parsed.recommendations), 1)

    def test_hallucination_guard_grounded(self):
        guard = HallucinationGuard(self.registry)
        grounded_text = "Sales correlate with promo r=0.84 and multiplier 2.1x."
        is_valid = guard.verify_text_grounding(grounded_text, dataset_id="ds-1")
        self.assertTrue(is_valid)

    def test_hallucination_guard_ungrounded_rejection(self):
        guard = HallucinationGuard(self.registry)
        ungrounded_text = "Store revenue grew by 99.4% with 88.2% margin rate."
        with self.assertRaises(LLMGroundingValidationError):
            guard.verify_text_grounding(ungrounded_text, dataset_id="ds-1")


if __name__ == "__main__":
    unittest.main()
