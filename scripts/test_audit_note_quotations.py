#!/usr/bin/env python3

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_note_quotations import audit_rows


def statuses(*rows: str) -> list[tuple[str, str]]:
    table = ["| Referencia | Texto local | Función |", "| --- | --- | --- |", *rows]
    return [(quote.corpus, quote.status) for quote in audit_rows(table)]


class AuditNoteQuotationsTests(unittest.TestCase):
    def test_corpus_quotations_match(self) -> None:
        self.assertEqual(
            statuses("| #tehilim_100_5 | OE: **כי טוב יהוה לעולם חסדו**; TTH: «Porque bueno es יהוה, para siempre es su bondad» | x |"),
            [("hebrew", "match"), ("tth", "match")],
        )

    def test_plene_spelling_and_wrong_verse_are_mismatches(self) -> None:
        self.assertEqual(statuses("| #tehilim_122_2 | **עומדות היו רגלינו** | x |"), [("hebrew", "mismatch")])
        self.assertEqual(statuses("| #tehilim_100_4 | **כי טוב יהוה לעולם חסדו** | x |"), [("hebrew", "mismatch")])

    def test_ranges_and_ellipses_match_across_verses(self) -> None:
        self.assertEqual(statuses("| #tehilim_100_3-5 | **דעו כי יהוה … כי טוב יהוה** | x |"), [("hebrew", "match")] * 2)

    def test_tth_psalm_numbering_without_superscription_matches(self) -> None:
        self.assertEqual(
            statuses("| #tehilim_13_2 | TTH: «¿Hasta cuándo, יהוה, me olvidarás siempre?» | x |"),
            [("tth", "match")],
        )

    def test_explicit_tth_verse_label_selects_the_tth_verse(self) -> None:
        self.assertEqual(
            statuses("| #tehilim_51_17 | TTH 51:15: «Adonai, abre mis labios, y mi boca dará a conocer tu alabanza.» | x |"),
            [("tth", "match")],
        )
        self.assertEqual(
            statuses("| #tehilim_51_17 | TTH 51:14: «Adonai, abre mis labios, y mi boca dará a conocer tu alabanza.» | x |"),
            [("tth", "mismatch")],
        )

    def test_tth_quotation_with_current_transliteration_matches(self) -> None:
        self.assertEqual(
            statuses("| #tehilim_97_8 | TTH: «y se regocijaron las hijas de Yehudáh» | x |"),
            [("tth", "match")],
        )

    def test_paraphrase_labeled_as_tth_is_a_mismatch(self) -> None:
        self.assertEqual(statuses("| #tehilim_13_1 | TTH: «Para el vencedor. De David.» | x |"), [("tth", "mismatch")])

    def test_last_column_and_divine_name_in_prose_are_not_quotations(self) -> None:
        self.assertEqual(statuses("| #tehilim_100_1 | La clase dirige la alabanza a יהוה | **עומדות** |"), [])


if __name__ == "__main__":
    unittest.main()
