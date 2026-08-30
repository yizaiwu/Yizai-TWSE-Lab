# -*- coding: utf-8 -*-
"""
Unit tests for Taiwan Stock Momentum Model
"""
import unittest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.momentum_strategy import TaiwanMomentumModel, MomentumReport
from src.scanner import TaiwanStockMomentumScanner

class TestTaiwanMomentumModel(unittest.TestCase):

    def test_bullish_momentum_stock(self):
        # 測試超級動能股
        report = TaiwanMomentumModel.evaluate_stock(
            symbol="2330",
            name="台積電",
            current_price=1050.0,
            ma5=1030.0,
            ma20=1000.0,
            ma60=950.0,
            high_20d=1050.0,
            high_60d=1050.0,
            today_volume=45000,
            ma20_volume=20000,
            avg_amount_ntd=45_000_000_000,
            it_streak_days=6,
            it_net_buy_shares=4000,
            foreign_streak_days=4,
            foreign_net_buy_shares=15000,
            revenue_yoy_pct=35.0,
            revenue_mom_pct=12.0,
            is_revenue_ath=True,
            is_attention=False,
            is_disposition=False,
        )
        self.assertGreaterEqual(report.total_score, 90.0)
        self.assertIn("極強動能", report.rating)
        self.assertTrue(report.risk_scan.passed)
        self.assertIn("多頭排列", report.dimensions["tech"].highlights[0])

    def test_disposition_risk_gate(self):
        # 測試處置股一票否決機制
        report = TaiwanMomentumModel.evaluate_stock(
            symbol="9999",
            name="處置測試股",
            current_price=100.0,
            ma5=98.0,
            ma20=90.0,
            ma60=80.0,
            high_20d=100.0,
            high_60d=100.0,
            today_volume=5000,
            ma20_volume=2000,
            avg_amount_ntd=500_000_000,
            it_streak_days=3,
            it_net_buy_shares=500,
            foreign_streak_days=2,
            foreign_net_buy_shares=1000,
            revenue_yoy_pct=25.0,
            revenue_mom_pct=5.0,
            is_attention=True,
            is_disposition=True, # 處置股
        )
        self.assertFalse(report.risk_scan.passed)
        self.assertIn("風控一票否決", report.rating)

    def test_scanner_ranking(self):
        scanner = TaiwanStockMomentumScanner()
        stock_list = [
            {
                "symbol": "2330",
                "name": "台積電",
                "current_price": 1050.0,
                "ma5": 1030.0,
                "ma20": 1000.0,
                "ma60": 950.0,
                "high_20d": 1050.0,
                "high_60d": 1050.0,
                "today_volume": 45000,
                "ma20_volume": 20000,
                "avg_amount_ntd": 45000000000,
                "it_streak_days": 6,
                "it_net_buy_shares": 4000,
                "foreign_streak_days": 4,
                "foreign_net_buy_shares": 15000,
                "revenue_yoy_pct": 35.0,
                "revenue_mom_pct": 12.0,
                "is_revenue_ath": True,
            },
            {
                "symbol": "2317",
                "name": "鴻海",
                "current_price": 180.0,
                "ma5": 182.0,
                "ma20": 185.0,
                "ma60": 190.0,
                "high_20d": 190.0,
                "high_60d": 200.0,
                "today_volume": 20000,
                "ma20_volume": 30000,
                "avg_amount_ntd": 3600000000,
                "it_streak_days": -2,
                "it_net_buy_shares": -500,
                "foreign_streak_days": -3,
                "foreign_net_buy_shares": -2000,
                "revenue_yoy_pct": 5.0,
                "revenue_mom_pct": -2.0,
                "is_revenue_ath": False,
            }
        ]
        reports = scanner.scan_batch(stock_list)
        self.assertEqual(len(reports), 2)
        self.assertEqual(reports[0].symbol, "2330")
        self.assertGreater(reports[0].total_score, reports[1].total_score)

if __name__ == "__main__":
    unittest.main()
