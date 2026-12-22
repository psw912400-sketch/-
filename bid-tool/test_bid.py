import json
import unittest
from datetime import datetime

import calc
import g2b


def reply(items, total=None):
    return json.dumps({"response": {"header": {"resultCode": "00"},
                                    "body": {"items": items, "totalCount": total or len(items)}}})


class CalcTest(unittest.TestCase):
    def test_floor_price(self):
        self.assertEqual(calc.floor_price(100_000_000, 87.745), 87_745_000)
        self.assertEqual(calc.floor_price(100_000_000, 87.745, 10_000_000), 88_970_500)
        self.assertEqual(calc.floor_price(1001, 87.745), 879)  # 올림

    def test_analyze(self):
        r = calc.analyze(100_000_000, 87.745)
        bids = [x["bid"] for x in r["rows"]]
        self.assertEqual(bids, sorted(bids))
        self.assertAlmostEqual(r["rows"][3]["bid"], r["center"], delta=100_000)
        self.assertTrue(all(85_900_000 < b < 89_600_000 for b in bids))

    def test_invalid(self):
        for args in [(0, 87), (100, 0), (100, 87, 200)]:
            with self.assertRaises(ValueError):
                calc.analyze(*args)


class ApiTest(unittest.TestCase):
    def test_search_splits_dedupes_and_keeps_latest(self):
        urls = []

        def fetch(url):
            urls.append(url)
            return reply([{"bidNtceNo": "A", "bidNtceOrd": "000"}, {"bidNtceNo": "A", "bidNtceOrd": "001"}])

        got = g2b.search("k%3D", ["청소", "미화"], days=14, now=datetime(2026, 12, 22), fetch=fetch)
        self.assertEqual(len(urls), 4)
        self.assertIn("serviceKey=k%3D&", urls[0])
        self.assertEqual(got, [{"bidNtceNo": "A", "bidNtceOrd": "001"}])

    def test_falls_back_to_second_address(self):
        def fetch(url):
            return "<error/>" if "Service/" in url else reply([])

        self.assertEqual(g2b.call("k", "op", {}, fetch=fetch), ([], 0))

    def test_error(self):
        with self.assertRaises(g2b.ApiError):
            g2b.parse("<OpenAPI_ServiceResponse>SERVICE KEY IS NOT REGISTERED</OpenAPI_ServiceResponse>")


if __name__ == "__main__":
    unittest.main()
