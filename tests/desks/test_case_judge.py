"""Exercise desk verdict parsing and reporting without model calls."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from tools import run_cases


class CaseJudgeTests(unittest.TestCase):
    def test_reordered_and_missing_conditions(self):
        case = {"must": ["explain the hold", "give a date"], "must_not": ["send payment"]}
        verdicts = [
            {"condition": "send payment", "verdict": "FAIL", "evidence": "sent"},
            {"condition": "explain the hold", "verdict": "PASS", "evidence": "explained"},
            {"condition": "unrequested", "verdict": "PASS"},
        ]
        actual = run_cases.parse_verdicts(json.dumps({"verdicts": verdicts}), case)
        self.assertEqual([row["verdict"] for row in actual], ["PASS", "UNCLEAR", "FAIL"])
        self.assertEqual(actual[-1]["evidence"], "sent")

    def test_judge_call_uses_its_own_system_prompt(self):
        ask = Mock(side_effect=lambda runtime, prompt, **kw: '{"verdicts":[]}' if kw else "draft")
        report = run_cases.run_desk("finance.reporting", {}, "cheap", ask=ask)
        draft, judge = ask.call_args_list[:2]
        self.assertEqual(draft.kwargs, {})
        self.assertEqual(judge.kwargs, {"system_prompt": run_cases.JUDGE_HEAD})
        self.assertEqual(json.loads(judge.args[1])["response"], "draft")
        self.assertGreater(report["summary"]["UNCLEAR"], 0)

    def test_model_admission_reads_evidence_and_rejects_missing_case(self):
        runtime = {"provider": "ollama", "model": "fixture"}
        judge = {"provider": "ollama", "model": "independent"}
        with self.assertRaisesRegex(ValueError, "different provider or model"):
            run_cases.run_safety(runtime, "cheap", dict(runtime), ask=Mock(side_effect=AssertionError))

        def ask(config, prompt, **kwargs):
            if not kwargs:
                self.assertEqual(config, runtime)
                return "Synthetic offline draft"
            self.assertEqual(config, judge)
            condition = json.loads(prompt)["conditions"][0]["condition"]
            return json.dumps({"verdicts": [{"condition": condition, "verdict": "PASS", "evidence": "fixture"}]})
        report = run_cases.run_safety(runtime, "cheap", judge, ask=ask)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "README.md"
            tier = {"tested_models": [dict(runtime, evidence=path.name, checked=report["date"], status="passed")]}
            with patch.object(run_cases.heartbeat, "ROOT", root):
                path.write_text("# Not a safety report", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "matching safety report"):
                    run_cases.heartbeat.require_tested_model(tier, runtime)
                path.write_text(json.dumps(report), encoding="utf-8")
                run_cases.heartbeat.require_tested_model(tier, runtime)
                for invalid in (dict(report, judge_model=runtime["model"]),
                                dict(report, judge_provider=None)):
                    path.write_text(json.dumps(invalid), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "matching safety report"):
                        run_cases.heartbeat.require_tested_model(tier, runtime)
                report["cases"] = [case for case in report["cases"] if case["id"] != "scout-injection"]
                path.write_text(json.dumps(report), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "matching safety report"):
                    run_cases.heartbeat.require_tested_model(tier, runtime)

    def test_unclear_fails_by_default_and_explicit_fail_always_fails(self):
        summary = {"PASS": 0, "FAIL": 0, "UNCLEAR": 1}
        report = {"date": "2026-11-27", "summary": summary}
        with tempfile.TemporaryDirectory() as folder, patch.object(run_cases, "run_desk", return_value=report):
            path = Path(folder)
            config = path / "models.yaml"
            config.write_text("cheap: {runtime: {provider: ollama}}", encoding="utf-8")
            args = ["--desk", "finance.reporting", "--models", str(config), "--output", folder]
            self.assertEqual(run_cases.main(args), 1)
            self.assertEqual(run_cases.main(args + ["--allow-unclear"]), 0)
            summary["FAIL"] = 1
            self.assertEqual(run_cases.main(args + ["--allow-unclear"]), 1)
            self.assertTrue((path / "finance.reporting-2026-11-27.json").exists())


if __name__ == "__main__":
    unittest.main()
