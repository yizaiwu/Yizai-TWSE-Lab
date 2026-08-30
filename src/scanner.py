# -*- coding: utf-8 -*-
"""
Taiwan Stock Momentum Scanner (台股動能掃描與排行工具)
Author: Yizai-TWSE-Lab
"""

from typing import List, Dict, Optional, Any
import sys
from .momentum_strategy import TaiwanMomentumModel, MomentumReport

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    pd = None
    HAS_PANDAS = False


class TaiwanStockMomentumScanner:
    """
    動能掃描器：接收股票清單與相關指標數據，進行批次評分、篩選與排行
    """

    def __init__(self):
        self.results: List[MomentumReport] = []

    def scan_stock(self, stock_params: Dict[str, Any]) -> MomentumReport:
        report = TaiwanMomentumModel.evaluate_stock(**stock_params)
        self.results.append(report)
        return report

    def scan_batch(self, stock_list: List[Dict[str, Any]]) -> List[MomentumReport]:
        self.results = []
        for s in stock_list:
            self.scan_stock(s)
        self.results.sort(key=lambda r: r.total_score, reverse=True)
        return self.results

    def get_summary_records(self) -> List[Dict[str, Any]]:
        records = []
        for idx, r in enumerate(self.results, start=1):
            records.append({
                "排名": idx,
                "代號": r.symbol,
                "名稱": r.name,
                "股價": r.current_price,
                "動能總分": round(r.total_score, 1),
                "技術分(30)": round(r.dimensions["tech"].raw_score, 1),
                "量能分(20)": round(r.dimensions["volume"].raw_score, 1),
                "法人分(25)": round(r.dimensions["institutional"].raw_score, 1),
                "營收分(25)": round(r.dimensions["revenue"].raw_score, 1),
                "風控狀態": r.risk_scan.risk_summary,
                "評級": r.rating,
                "操作建議": r.action_suggestion,
            })
        return records

    def get_summary_dataframe(self):
        records = self.get_summary_records()
        if HAS_PANDAS:
            return pd.DataFrame(records)
        return records

    def to_markdown_summary(self, title: str = "台股多因子動能排行榜") -> str:
        records = self.get_summary_records()
        if not records:
            return "無符合條件之標的。"

        lines = [f"## 🏆 {title}\n"]
        lines.append(f"**掃描時間**：{self.results[0].analysis_date if self.results else 'N/A'}")
        lines.append(f"**掃描標的總數**：{len(self.results)} 檔\n")
        
        lines.append("| 排名 | 代號 | 股票名稱 | 當前股價 | 動能總分 | 技術(30) | 量能(20) | 法人(25) | 營收(25) | 風險狀態 | 評級 |")
        lines.append("|------|------|----------|----------|----------|----------|----------|----------|----------|----------|------|")
        for row in records:
            lines.append(f"| {row['排名']} | {row['代號']} | {row['名稱']} | {row['股價']:,.2f} | **{row['動能總分']}** | {row['技術分(30)']} | {row['量能分(20)']} | {row['法人分(25)']} | {row['營收分(25)']} | {row['風控狀態']} | {row['評級']} |")

        lines.append("\n### 🎯 Top 3 動能領頭羊進出場計畫\n")
        top3 = self.results[:3]
        for idx, r in enumerate(top3, start=1):
            lines.append(f"#### {idx}. {r.name}({r.symbol}) - 動能得分 **{r.total_score:.1f}分** ({r.rating})")
            lines.append(f"- **進場參考**：{r.entry_price_plan}")
            lines.append(f"- **停利目標**：{r.take_profit_plan}")
            lines.append(f"- **嚴格停損**：🔴 **{r.stop_loss_plan}**\n")

        lines.append("---")
        lines.append("> ⚠️ 免責聲明：本動能排行榜僅供策略研究使用，投資人應獨立判斷並自負風險。")
        return "\n".join(lines)
