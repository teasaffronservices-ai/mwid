"""Check the routing links in MWID's repository-local Agent Skills."""

from pathlib import Path
import re
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / ".agents/skills"
AGENTS = ROOT / "org/agents"
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
LINK = re.compile(r"\]\(([^)]+)\)")


class DepartmentSkillsTests(unittest.TestCase):
    def test_metadata_and_desk_links_match_the_department_agents(self):
        expected = {
            f"mwid-{department.name}": set(department.glob("*.md"))
            for department in AGENTS.iterdir()
            if department.is_dir()
        }
        skills = {folder.name: folder / "SKILL.md" for folder in SKILLS.iterdir() if folder.is_dir()}
        self.assertEqual(set(skills), set(expected))
        for name, skill in sorted(skills.items()):
            with self.subTest(skill=name):
                content = skill.read_text(encoding="utf-8")
                frontmatter = re.match(r"\A---\n(.+?)\n---\n", content, re.DOTALL)
                self.assertIsNotNone(frontmatter)
                metadata = yaml.safe_load(frontmatter[1])
                self.assertEqual(metadata["name"], name)
                self.assertRegex(name, re.compile(rf"\A{NAME.pattern}\Z"))
                self.assertLessEqual(len(name), 64)
                self.assertIsInstance(metadata["description"], str)
                self.assertTrue(metadata["description"].strip())
                self.assertLessEqual(len(metadata["description"]), 1024)

                desks = []
                for link in LINK.findall(content[frontmatter.end():]):
                    self.assertTrue(link.startswith("../../../"), link)
                    target = (skill.parent / link).resolve()
                    self.assertTrue(target.is_relative_to(ROOT) and target.is_file(), link)
                    if target.is_relative_to(AGENTS):
                        desks.append(target)
                self.assertCountEqual(desks, expected[name])


if __name__ == "__main__":
    unittest.main()
