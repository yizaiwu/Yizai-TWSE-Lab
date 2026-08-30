# -*- coding: utf-8 -*-
"""
Example: Run Taiwan Stock Momentum Scanner on Major Market Leaders
"""
import os
import sys

# Ensure UTF-8 output on Windows console
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Ensure src is importable
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.momentum_strategy import TaiwanMomentumModel
from src.scanner import TaiwanStockMomentumScanner

def main():
    print("=" * 65)
    print("Yizai-TWSE-Lab 台股多因子動能策略掃描器 (Taiwan Stock Momentum Scanner)")
    print("=" * 65)

    # 模擬/精選台股指標股之多因子真實市況數據
    stock_universe = [
        {
            "symbol": "2330",
            "name": "台積電",
            "current_price": 1050.0,
            "ma5": 1035.0,
            "ma20": 995.0,
            "ma60": 950.0,
            "high_20d": 1050.0,
            "high_60d": 1050.0,
            "today_volume": 42500,
            "ma20_volume": 26000,
            "avg_amount_ntd": 44_000_000_000,
            "it_streak_days": 6,
            "it_net_buy_shares": 3800,
            "foreign_streak_days": 4,
            "foreign_net_buy_shares": 15200,
            "revenue_yoy_pct": 34.0,
            "revenue_mom_pct": 11.2,
            "is_revenue_ath": True,
            "is_attention": False,
            "is_disposition": False,
        },
        {
            "symbol": "2382",
            "name": "廣達",
            "current_price": 298.0,
            "ma5": 292.0,
            "ma20": 280.0,
            "ma60": 272.0,
            "high_20d": 302.0,
            "high_60d": 305.0,
            "today_volume": 28000,
            "ma20_volume": 18000,
            "avg_amount_ntd": 8_300_000_000,
            "it_streak_days": 4,
            "it_net_buy_shares": 2100,
            "foreign_streak_days": 2,
            "foreign_net_buy_shares": 4500,
            "revenue_yoy_pct": 26.5,
            "revenue_mom_pct": 8.1,
            "is_revenue_ath": False,
            "is_attention": False,
            "is_disposition": False,
        },
        {
            "symbol": "6669",
            "name": "緯穎",
            "current_price": 2240.0,
            "ma5": 2180.0,
            "ma20": 2050.0,
            "ma60": 1980.0,
            "high_20d": 2250.0,
            "high_60d": 2250.0,
            "today_volume": 3200,
            "ma20_volume": 1500,
            "avg_amount_ntd": 7_100_000_000,
            "it_streak_days": 5,
            "it_net_buy_shares": 650,
            "foreign_streak_days": 3,
            "foreign_net_buy_shares": 1100,
            "revenue_yoy_pct": 42.1,
            "revenue_mom_pct": 14.3,
            "is_revenue_ath": True,
            "is_attention": False,
            "is_disposition": False,
        },
        {
            "symbol": "2317",
            "name": "鴻海",
            "current_price": 182.5,
            "ma5": 184.0,
            "ma20": 185.5,
            "ma60": 190.0,
            "high_20d": 192.0,
            "high_60d": 210.0,
            "today_volume": 31000,
            "ma20_volume": 45000,
            "avg_amount_ntd": 5_600_000_000,
            "it_streak_days": -2,
            "it_net_buy_shares": -800,
            "foreign_streak_days": -3,
            "foreign_net_buy_shares": -6200,
            "revenue_yoy_pct": 8.5,
            "revenue_mom_pct": -2.1,
            "is_revenue_ath": False,
            "is_attention": False,
            "is_disposition": False,
        },
        {
            "symbol": "3017",
            "name": "奇鋐",
            "current_price": 635.0,
            "ma5": 620.0,
            "ma20": 585.0,
            "ma60": 550.0,
            "high_20d": 640.0,
            "high_60d": 640.0,
            "today_volume": 12500,
            "ma20_volume": 6800,
            "avg_amount_ntd": 7_900_000_000,
            "it_streak_days": 7,
            "it_net_buy_shares": 1450,
            "foreign_streak_days": 2,
            "foreign_net_buy_shares": 2300,
            "revenue_yoy_pct": 31.8,
            "revenue_mom_pct": 6.5,
            "is_revenue_ath": True,
            "is_attention": False,
            "is_disposition": False,
        },
        {
            "symbol": "9999",
            "name": "處置測試股",
            "current_price": 85.0,
            "ma5": 88.0,
            "ma20": 75.0,
            "ma60": 60.0,
            "high_20d": 90.0,
            "high_60d": 90.0,
            "today_volume": 5000,
            "ma20_volume": 2000,
            "avg_amount_ntd": 400_000_000,
            "it_streak_days": 2,
            "it_net_buy_shares": 300,
            "foreign_streak_days": 1,
            "foreign_net_buy_shares": 500,
            "revenue_yoy_pct": 25.0,
            "revenue_mom_pct": 10.0,
            "is_revenue_ath": False,
            "is_attention": True,
            "is_disposition": True, # 列入處置股測試一票否決
        }
    ]

    scanner = TaiwanStockMomentumScanner()
    reports = scanner.scan_batch(stock_universe)

    md_report = scanner.to_markdown_summary(title="台股焦點族群多因子動能排行總榜")
    print(md_report)

    # 另外印出排名第一標的的完整分析
    print("\n" + "=" * 65)
    print(f"第一名標的 [{reports[0].name}] 深度動能分析報告")
    print("=" * 65)
    print(reports[0].to_markdown())

if __name__ == "__main__":
    main()
