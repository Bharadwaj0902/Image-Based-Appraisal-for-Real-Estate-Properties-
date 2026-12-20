import unittest
from types import SimpleNamespace

from locations import geocode_point, map_context, property_center


class LocationTests(unittest.TestCase):
    def test_no_landmarks(self):
        self.assertEqual(map_context([]), {"latt": None, "lonn": None})

    def test_origin_is_not_missing(self):
        self.assertEqual(property_center([SimpleNamespace(lati=0, longi=0)]), (0, 0))

    def test_average_with_decimal_strings(self):
        rows = (SimpleNamespace(lati=lat, longi=lon) for lat, lon in
                [("16.5", "81.25"), ("17.5", "81.75")])
        self.assertEqual(map_context(rows), {"latt": 17.0, "lonn": 81.5})

    def test_bad_coordinates(self):
        for lat, lon in [(91, 0), (0, -181), ("nan", 0), (None, 2), (3, "inf")]:
            with self.subTest(lat=lat, lon=lon), self.assertRaises(ValueError):
                property_center([SimpleNamespace(lati=lat, longi=lon)])

    def test_response_keeps_latitude_and_longitude_order(self):
        result = {"geometry": {"location": {"lat": 17, "lng": 81.5}}}
        self.assertEqual(geocode_point({"status": "OK", "results": [result]}), (17, 81.5))

    def test_empty_results(self):
        for status in ("OK", "ZERO_RESULTS", "REQUEST_DENIED"):
            self.assertIsNone(geocode_point({"status": status, "results": []}))

    def test_missing_geometry(self):
        with self.assertRaises(ValueError):
            geocode_point({"status": "OK", "results": [{}]})
