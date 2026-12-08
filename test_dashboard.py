"""Smoke tests for Airbnb dashboard filtering, KPIs, and chart generation."""

import unittest

import app as dashboard


class TestAirbnbDashboard(unittest.TestCase):
    def test_initial_dataset_stats(self):
        self.assertEqual(len(dashboard.df_listings), 18079)
        self.assertGreater(dashboard.MAX_PRICE, 2900)
        self.assertAlmostEqual(dashboard.df_listings["minimum_nights"].mean(), 3.6, delta=0.1)

    def test_filter_listings_room_type_and_price(self):
        all_filtered = dashboard.filter_listings("ALL", dashboard.MAX_PRICE)
        self.assertEqual(len(all_filtered), len(dashboard.df_listings))

        private_cheap = dashboard.filter_listings("Private room", 500)
        self.assertGreater(len(private_cheap), 0)
        self.assertTrue((private_cheap["room_type"] == "Private room").all())
        self.assertTrue((private_cheap["price"] <= 500).all())

    def test_empty_filter_graceful(self):
        empty = dashboard.filter_listings("Private room", 1)
        self.assertEqual(len(empty), 0)
        hist = dashboard.build_price_histogram(empty)
        pie = dashboard.build_room_type_pie(empty)
        map_fig = dashboard.build_listings_map(empty)
        self.assertIsNotNone(hist)
        self.assertIsNotNone(pie)
        self.assertIsNotNone(map_fig)

    def test_update_dashboard_callback(self):
        total, avg_price, avg_nights, hist, pie, map_fig = dashboard.update_dashboard(
            "Entire home/apt", 1000
        )
        self.assertNotEqual(total, "0")
        self.assertTrue(avg_price.startswith("$"))
        self.assertGreater(float(avg_nights), 0.0)
        self.assertEqual(len(hist.data), 1)
        self.assertEqual(len(pie.data), 1)
        self.assertEqual(len(map_fig.data), 1)


if __name__ == "__main__":
    unittest.main()
