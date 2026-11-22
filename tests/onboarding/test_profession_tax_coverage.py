from datetime import date
import importlib.util
import json
from pathlib import Path
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("onboarding", ROOT / "tools/onboarding.py")
onboarding = importlib.util.module_from_spec(spec)
spec.loader.exec_module(onboarding)

# National Portal of India's states and UTs calendar, checked 2026-11-22:
# https://www.india.gov.in/calendar?date=2028
JURISDICTIONS = (
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
    "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka",
    "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
    "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim",
    "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand",
    "West Bengal", "Andaman and Nicobar Islands", "Chandigarh",
    "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir",
    "Ladakh", "Lakshadweep", "Puducherry",
)


class ProfessionTaxCoverageTests(unittest.TestCase):
    def test_unresolved_jurisdictions_match_open_holes(self):
        board = (ROOT / "HOLES.md").read_text()
        records = json.loads(board.split("```json\n", 1)[1].split("\n```", 1)[0])
        documented = [
            jurisdiction
            for record in records if record["status"] == "open"
            for jurisdiction in record.get("profession_tax_jurisdictions", [])
        ]
        self.assertEqual(len(documented), len(set(documented)), "Duplicate jurisdiction in HOLES.md")

        rules = yaml.safe_load((ROOT / "rules/india/state.yaml").read_text())
        # Audit the current registry revision as of its newest coverage check.
        # Runtime expiry behavior is exercised separately against explicit dates.
        as_of = max(
            date.fromisoformat(str(rule["checked"]))
            for rule in rules
            if any(key in rule for key in (
                "screening_states", "non_levying_states",
                "local_body_states", "unresolved_states",
            ))
        )
        unresolved = {
            jurisdiction for jurisdiction in JURISDICTIONS
            if onboarding.professional_tax_gate(jurisdiction, today=as_of) is None
        }
        self.assertSetEqual(unresolved, set(documented))
