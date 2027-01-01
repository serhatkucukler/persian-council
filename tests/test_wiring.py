"""Checks the wiring of the council in SKILL.md: who sits in it and who hears whom.

Reads the repository only. No network, no model, nothing is written.
These tests prove what the instructions say, not how a model follows them.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "persian-council" / "SKILL.md"

WIRING = {
    "Drunk Ares": {"BRIEF"},
    "Sober Ares": {"BRIEF"},
    "Drunk Athena": {"BRIEF"},
    "Sober Athena": {"BRIEF", "NOTES"},
    "Ares Referee": {"BRIEF", "DRUNK_ARES", "SOBER_ARES"},
    "Athena Referee": {"BRIEF", "NOTES", "DRUNK_ATHENA", "SOBER_ATHENA"},
    "Hamartia": {"BRIEF", "NOTES", "ARES_REFEREE", "ATHENA_REFEREE"},
    "Synthesis Writer": {"BRIEF", "DRUNK_ARES", "SOBER_ARES", "DRUNK_ATHENA", "SOBER_ATHENA",
                         "ARES_REFEREE", "ATHENA_REFEREE", "HAMARTIA"},
}


def prompts(text):
    """Seat name -> prompt, in file order."""
    part = text.split("## Step 4:", 1)[1].split("## Step 5:", 1)[0]
    return dict(re.findall(r"^### (.+?)\n\n```\n(.*?)\n```", part, re.M | re.S))


def table(text):
    """Seat name -> (round, what the table says it receives)."""
    rows = re.findall(r"^\| (\d) \| (.+?) \| (.+?) \|$", text, re.M)
    return {seat: (int(number), receives) for number, seat, receives in rows}


class Wiring(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = SKILL.read_text(encoding="utf-8")
        cls.prompts = prompts(cls.text)
        cls.table = table(cls.text)

    def test_eight_seats_in_the_same_order(self):
        self.assertEqual(list(self.prompts), list(WIRING))
        self.assertEqual(list(self.table), list(WIRING))

    def test_each_prompt_receives_exactly_its_papers(self):
        for seat, papers in WIRING.items():
            found = re.findall(r"\{([A-Z_]+)\}", self.prompts[seat])
            self.assertEqual(sorted(found), sorted(papers), seat)

    def test_first_round_seats_do_not_hear_each_other(self):
        first = [seat for seat, (number, _) in self.table.items() if number == 1]
        self.assertEqual(first, list(WIRING)[:4])
        for seat in first:
            self.assertLessEqual(set(re.findall(r"\{([A-Z_]+)\}", self.prompts[seat])), {"BRIEF", "NOTES"}, seat)
            for other in first:
                if other != seat:
                    self.assertNotIn(other, self.prompts[seat])

    def test_table_and_prompts_agree_on_the_notes(self):
        for seat, (_, receives) in self.table.items():
            self.assertEqual("notes" in receives, "NOTES" in WIRING[seat], seat)

    def test_every_answer_is_heard_later(self):
        order = list(WIRING)
        for i, seat in enumerate(order[:-1]):
            name = seat.upper().replace(" ", "_")
            self.assertTrue(any(name in WIRING[later] for later in order[i + 1:]), seat)
            self.assertFalse(any(name in WIRING[earlier] for earlier in order[:i + 1]), seat)


class Header(unittest.TestCase):
    def test_name_matches_folder_and_nothing_is_pre_approved(self):
        header = SKILL.read_text(encoding="utf-8").split("---", 2)[1]
        self.assertIn(f"name: {SKILL.parent.name}\n", header)
        self.assertNotIn("allowed-tools", header)
        self.assertNotIn("hooks", header)


if __name__ == "__main__":
    unittest.main()
