"""Regression tests for the score grid, without producing or using audio."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/guitar-tab/scripts"))
from entry import grid


class FinalBarTimingTests(unittest.TestCase):
    def test_explicit_and_legacy_tempo_units(self):
        cases = [
            ({"bpm_unit": "quarter"}, 1.5),
            ({"bpm_unit": "dotted_quarter"}, 1.0),
            ({}, 1.5),  # Older 6/8 scores without entries use quarter BPM.
            ({"entries": []}, 1.0),
            ({"entries": [], "bpm_unit": "quarter"}, 1.5),
            ({"bpm_unit": "quarter", "last_seconds": 1.25}, 1.25),
        ]
        for fields, length in cases:
            with self.subTest(fields=fields):
                score = {"meter": "6/8", "bpm": 120, "bars": [[0], [1.7]], **fields}
                starts, slots, group, _ = grid(score)
                self.assertEqual(starts[:2], [0.0, 1.7])
                self.assertAlmostEqual(starts[-1] - starts[-2], length)
                self.assertEqual((slots, group), (6, 3))

    def test_simple_meters_keep_quarter_note_timing(self):
        for meter, length in (("2/4", 1.0), ("3/4", 1.5), ("4/4", 2.0)):
            with self.subTest(meter=meter):
                starts, *_ = grid({"meter": meter, "bpm": 120, "bars": [[0]]})
                self.assertAlmostEqual(starts[-1], length)

    def test_pickup_marks_and_explicit_bar_starts_do_not_change(self):
        score = {"meter": "6/8", "bpm": 120, "bars": [[0], [1.7]],
                 "entries": [[2, 2]], "bpm_unit": "quarter"}
        starts, slots, group, marks = grid(score)
        self.assertEqual(starts, [0.0, 1.7, 3.2])
        self.assertEqual((slots, group), (6, 3))
        self.assertEqual(marks, {(0, 4), (0, 5), (1, 0)})

    def test_nonpositive_last_bar_is_rejected(self):
        with self.assertRaises(ValueError):
            grid({"meter": "6/8", "bpm": 120, "bars": [[0]], "last_seconds": 0})

    def test_invalid_tempo_unit_is_rejected(self):
        with self.assertRaises(ValueError):
            grid({"meter": "6/8", "bpm": 120, "bars": [[0]], "bpm_unit": "eighth"})


if __name__ == "__main__":
    unittest.main()
