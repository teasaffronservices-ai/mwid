import importlib.util
from pathlib import Path
import unittest


spec = importlib.util.spec_from_file_location(
    "structure", Path(__file__).resolve().parents[1] / "check_structure.py"
)
structure = importlib.util.module_from_spec(spec)
spec.loader.exec_module(structure)


class BoardItemsTest(unittest.TestCase):
    def test_active_rows_require_ids_and_accepted_legacy_rows_can_omit_them(self):
        board = "- [x] Legacy item\n- [b] [built] Built item\n- [ ] Open item\n"
        self.assertEqual(
            structure.board_item_errors(board),
            ["BUILD_BOARD.md:3: missing or invalid item ID"],
        )

    def test_duplicate_text_and_ids_are_detected_independently(self):
        board = (
            "- [x] [original] Build playbooks\n"
            "- [b] [copy] build  PLAYBOOKS\n"
            "- [ ] [original] Different work\n"
        )
        self.assertEqual(
            structure.board_item_errors(board),
            [
                "BUILD_BOARD.md:2: duplicate item text (line 1)",
                "BUILD_BOARD.md:3: duplicate item ID original (line 1)",
            ],
        )
