"""Offline checks for the archived bytes and the ranking operation."""

import unittest

from reproduce import ARCHIVE, OUTPUT_SHA256, checked_bytes, ranked_csv


class SubmissionTest(unittest.TestCase):
    def test_kaggle_archive(self):
        data = checked_bytes(ARCHIVE, OUTPUT_SHA256)
        self.assertEqual(len(data), 5_997_353)
        self.assertEqual(data.count(b"\n"), 299_868)

    def test_ascending_ranks_in_original_order(self):
        data = b"id,attrition\n10,0.9\n11,0.1\n12,0.5\n"
        self.assertEqual(
            ranked_csv(data, 10, 3),
            b"id,attrition\n10,1.0000000000\n11,0.3333333333\n12,0.6666666667\n",
        )

    def test_reject_wrong_ids_ties_invalid_values_and_missing_rows(self):
        for final in [b"10,0.4", b"12,0.4", b"11,0.2", b"11,nan", b"11,1.2", b""]:
            with self.subTest(last_row=final), self.assertRaises(ValueError):
                ranked_csv(b"id,attrition\n10,0.2\n" + final, 10, 2)


if __name__ == "__main__":
    unittest.main()
