# -*- coding: utf-8 -*-
"""
巴菲特價值投資指標 — 範例腳本

使用方式：
    .venv\\Scripts\\python.exe examples\\buffett_scan.py 2330
    .venv\\Scripts\\python.exe examples\\buffett_scan.py 2330 2317 2454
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
from src.buffett_value_scorer import BuffettValueScorer


def main():
    load_dotenv()

    stock_ids = sys.argv[1:] if len(sys.argv) > 1 else ["2330"]

    scorer = BuffettValueScorer()

    reports = []
    for sid in stock_ids:
        report = scorer.evaluate(sid)
        reports.append(report)
        print()
        print(report.to_markdown())
        print()

    # 多檔時印出排行總表
    if len(reports) > 1:
        print("=" * 60)
        print("## 巴菲特價值投資排行")
        print()
        print("| 排名 | 代號 | 總分 | 評級 |")
        print("|:----:|:----:|:----:|------|")
        reports.sort(key=lambda r: r.total_score, reverse=True)
        for idx, r in enumerate(reports, 1):
            print(f"| {idx} | {r.stock_id} | {r.total_score:.1f} | {r.rating} |")


if __name__ == "__main__":
    main()
