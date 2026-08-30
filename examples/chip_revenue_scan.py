# -*- coding: utf-8 -*-
"""
籌碼強度 × 月營收動能 v2 — 範例腳本

使用方式：
    .venv\\Scripts\\python.exe examples\\chip_revenue_scan.py 2330
    .venv\\Scripts\\python.exe examples\\chip_revenue_scan.py 2330 2317 2454 2382 3008
"""

import os
import sys

# 確保 Windows 終端正確顯示 UTF-8
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# 確保專案根目錄在 sys.path 中
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from dotenv import load_dotenv
from src.chip_revenue_scorer import ChipRevenueScorer


def main():
    load_dotenv()

    stock_ids = sys.argv[1:] if len(sys.argv) > 1 else ["2330"]

    scorer = ChipRevenueScorer()

    if len(stock_ids) == 1:
        # 單檔：印出完整報告
        report = scorer.evaluate(stock_ids[0])
        print()
        print(report.to_markdown())
    else:
        # 多檔：批量評分 + 排行榜
        reports = scorer.batch_evaluate(stock_ids)

        # 排行榜
        print()
        print("=" * 80)
        print("## 🏆 籌碼強度 × 月營收動能 v2 排行榜")
        print()
        print(
            "| 排名 | 代號 | 總分 | 籌碼強度 | 累計量 | "
            "營收YoY | 營收創高 | 外資 | 評級 |"
        )
        print(
            "|:----:|:----:|:----:|:-------:|:-----:|"
            ":------:|:-------:|:----:|------|"
        )
        for idx, r in enumerate(reports, 1):
            chip = r.factors.get("ChipIntensity")
            accum = r.factors.get("TrustAccum")
            yoy = r.factors.get("RevenueYoY")
            high = r.factors.get("RevenueHigh")
            foreign = r.factors.get("ForeignFlow")

            chip_s = f"{chip.score:.0f}" if chip else "—"
            accum_s = f"{accum.score:.0f}" if accum else "—"
            yoy_s = f"{yoy.score:.0f}" if yoy else "—"
            high_s = f"{high.score:.0f}" if high else "—"
            foreign_s = f"{foreign.score:.0f}" if foreign else "—"
            warn = " ⚠️" if r.liquidity_warning else ""

            print(
                f"| {idx} | {r.stock_id}{warn} | "
                f"**{r.total_score:.0f}** | "
                f"{chip_s}/25 | {accum_s}/15 | "
                f"{yoy_s}/20 | {high_s}/25 | "
                f"{foreign_s}/15 | "
                f"{r.rating_emoji} {r.rating} |"
            )

        print()

        # 每檔的詳細報告
        for r in reports:
            print(r.to_markdown())
            print()


if __name__ == "__main__":
    main()
