"""Check that each actual desk has runnable, traceable saved acceptance inputs."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]


class SavedDeskCases(unittest.TestCase):
    def test_every_agent_points_to_nonempty_cases(self):
        agents = list((ROOT / 'org/agents').glob('*/*.md'))
        self.assertTrue(agents)
        paths = set()
        for agent in agents:
            with self.subTest(agent=agent.relative_to(ROOT)):
                text = agent.read_text()
                desk = re.search(r'^id: (.+)$', text, re.M).group(1)
                target = re.search(r'^tests: (.+)$', text, re.M).group(1)
                self.assertNotIn(target, paths)
                paths.add(target)
                data = json.loads((ROOT / target).read_text())
                self.assertEqual(data['desk'], desk)
                self.assertTrue(data['cases'])
                for case in data['cases']:
                    self.assertTrue(case['input'].strip())
                    self.assertTrue((ROOT / 'tests/businesses' / case['business'] / 'fixture.json').is_file())
                    self.assertTrue(case.get('expected') or case.get('must'))
                if data.get('status') == 'not_run':
                    self.assertEqual(data['agent'], agent.relative_to(ROOT).as_posix())
                    self.assertTrue((ROOT / data['playbook']).is_file())
                    self.assertTrue(data['source_basis'])
                    self.assertEqual({c['business'] for c in data['cases']},
                                     {'food-d2c', 'service-freelancer', 'marketplace-reseller'})
                    ids = [c['id'] for c in data['cases']]
                    self.assertEqual(len(ids), len(set(ids)))
                    for case in data['cases']:
                        self.assertTrue(case['must'])
                        self.assertTrue(case['must_not'])
                        self.assertTrue(case['log'])
                        self.assertNotIn('observed', case)
                    self.assertIn('no-data-founder-unavailable', ids)
        chart = (ROOT / 'org/chart.yaml').read_text()
        chart_desks = re.findall(r'^      - (.+)$', chart, re.M)
        agent_ids = [re.search(r'^id: (.+)$', a.read_text(), re.M).group(1) for a in agents]
        self.assertEqual(set(chart_desks), set(agent_ids))
        self.assertEqual(len(chart_desks), len(agent_ids))


if __name__ == '__main__':
    unittest.main()
