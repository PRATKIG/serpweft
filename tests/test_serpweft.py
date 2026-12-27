import tempfile
import unittest
from pathlib import Path

from serpweft import Curve, Row, competing, load, low_clicks, nearly_there, without_brand

EXAMPLE = Path(__file__).parent.parent / "examples" / "search-console.csv"


def read(text):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "x.csv"
        path.write_text(text, encoding="utf-8")
        return load(path)


class Loading(unittest.TestCase):
    def test_merges_days_and_weights_position(self):
        rows = read("Query,Page,Clicks,Impressions,Position\nA,/a,1,100,2\na,/a,3,300,6\n")
        self.assertEqual(rows, [Row("a", "/a", 4, 400, 5.0)])

    def test_accepts_bom_and_thousands_separators(self):
        rows = read('\ufeffTop queries,URL,Clicks,Impressions,CTR,Position\nx,/x,"1,000","20,000",5%,3\n')
        self.assertEqual((rows[0].clicks, rows[0].impressions), (1000, 20000))

    def test_names_the_missing_column_and_bad_line(self):
        with self.assertRaisesRegex(ValueError, "page"):
            read("query,clicks,impressions,position\n")
        with self.assertRaisesRegex(ValueError, "line 2"):
            read("query,page,clicks,impressions,position\na,/a,x,1,1\n")


class CurveTest(unittest.TestCase):
    def test_pools_positions_that_break_the_order(self):
        curve = Curve([Row("a", "/", 30, 100, 1), Row("b", "/", 5, 100, 2), Row("c", "/", 15, 100, 3)])
        self.assertEqual([curve.rate(p) for p in (1, 2, 3)], [0.3, 0.1, 0.1])

    def test_never_rises_on_the_example(self):
        curve = Curve(load(EXAMPLE))
        rates = [curve.rate(p) for p in range(1, 21)]
        self.assertEqual(rates, sorted(rates, reverse=True))


class Findings(unittest.TestCase):
    def test_low_clicks_needs_more_than_chance(self):
        curve = Curve([Row("base", "/base", 10_000, 100_000, 3)])
        noise, real = Row("n", "/noise", 95, 1000, 3), Row("r", "/real", 40, 1000, 3)
        found = low_clicks([noise, real], curve)
        self.assertEqual([f.page for f in found], ["/real"])
        self.assertAlmostEqual(found[0].missed, 60)

    def test_nearly_there_ignores_page_one_and_tiny_queries(self):
        curve = Curve([Row("a", "/", 100, 1000, 5), Row("b", "/", 10, 1000, 12)])
        rows = [Row("hit", "/", 10, 1000, 12), Row("top", "/", 10, 1000, 3), Row("tiny", "/", 0, 20, 12)]
        self.assertEqual([(f.query, round(f.gain)) for f in nearly_there(rows, curve)], [("hit", 90)])

    def test_competing_ignores_minor_pages(self):
        rows = [Row("q", "/a", 1, 600, 4), Row("q", "/b", 1, 350, 6), Row("q", "/c", 0, 50, 30)]
        self.assertEqual([page for page, *_ in competing(rows)[0].pages], ["/a", "/b"])
        self.assertEqual(competing(rows[::2]), [])

    def test_example_finds_what_was_planted(self):
        rows = load(EXAMPLE)
        curve = Curve(rows)
        self.assertTrue(low_clicks(rows, curve)[0].page.endswith("/cold-brew"))
        self.assertEqual(nearly_there(rows, curve)[0].query, "best burr grinder")
        self.assertEqual({f.query for f in competing(rows)}, {"coffee grind size chart", "water for coffee"})

    def test_brand_filter(self):
        rows = [Row("Acme login", "/", 1, 1, 1), Row("tea", "/", 1, 1, 1)]
        self.assertEqual([r.query for r in without_brand(rows, "acme")], ["tea"])


if __name__ == "__main__":
    unittest.main()
