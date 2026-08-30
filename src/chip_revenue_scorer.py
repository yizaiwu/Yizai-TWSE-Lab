# -*- coding: utf-8 -*-
"""
籌碼強度 × 月營收動能 個股評分模組 v2 (Chip Revenue Momentum Scorer)

基於 FinLab 兩篇文章策略的綜合優化版：
  - https://finlab.finance/blog/python-get-taiwan-stock-data
  - https://finlab.finance/blog/institutional-strategy

使用 FinMind API 查詢投信/外資籌碼、成交量與月營收，
計算五因子複合評分（滿分 100 分）：
  1. 投信籌碼強度  (25 分) — 20 日投信淨買超 ÷ 20 日成交量（占比法）
  2. 投信累計買超量 (15 分) — 10 日投信淨買超絕對量是否 > 15 張（門檻法）
  3. 月營收 YoY     (20 分) — 最新月營收年增率（門檻提高至 20%）
  4. 營收創 12 月新高(25 分) — 近 3 月均值 vs 過去 12 個月最高
  5. 外資動向       (15 分) — 投信買+外資賣 的組合反而最佳（反直覺加分）

關鍵優化要點（來自第二篇文章的回測驗證）：
  - 投信買超比外資買超更有預測力（中位數 +0.46% vs +0.11%）
  - 「投信買＋外資賣」是四象限中未來報酬最佳的組合
  - 營收 YoY > 20% 是最佳門檻（10%/20%/30% 參數敏感度測試）
  - 純投信買超 CAGR 僅 9.7%，疊加營收後飆至 33.9%
  - 流動性門檻 300 張即可（原文設定）
"""

import os
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional

import pandas as pd

# 確保 Windows 終端正確顯示 UTF-8
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass
class FactorDetail:
    """單一因子的評分細節"""
    name: str
    score: float
    max_score: float
    raw_value: Optional[float]
    raw_label: str
    reason: str


@dataclass
class ChipRevenueReport:
    """籌碼強度 × 月營收動能 評估報告"""
    stock_id: str
    analysis_date: str
    total_score: float
    max_score: float = 100.0
    factors: Dict[str, FactorDetail] = field(default_factory=dict)
    rating: str = ""
    rating_emoji: str = ""
    liquidity_warning: str = ""
    data_note: str = ""

    def __post_init__(self):
        if self.total_score >= 80:
            self.rating = "A (強勢共振)"
            self.rating_emoji = "🟢"
        elif self.total_score >= 60:
            self.rating = "B (單因子偏強)"
            self.rating_emoji = "🟡"
        elif self.total_score >= 40:
            self.rating = "C (動能不足)"
            self.rating_emoji = "🟠"
        else:
            self.rating = "D (缺乏動能)"
            self.rating_emoji = "🔴"

    def to_markdown(self) -> str:
        """產出 Markdown 格式的評分報告"""
        lines = []
        lines.append(f"## 🚀 {self.stock_id} 籌碼強度 × 月營收動能 評分報告")
        lines.append(f"**分析日期**：{self.analysis_date}")
        lines.append(
            f"**綜合評分**：**{self.total_score:.0f}** / "
            f"{self.max_score:.0f} 分　"
            f"{self.rating_emoji} {self.rating}"
        )
        if self.liquidity_warning:
            lines.append(f"\n> ⚠️ {self.liquidity_warning}")
        lines.append("")

        # 因子評分表
        lines.append("| 因子 | 得分 | 原始數值 | 說明 |")
        lines.append("|------|:----:|---------|------|")

        order = [
            "ChipIntensity", "TrustAccum", "RevenueYoY",
            "RevenueHigh", "ForeignFlow",
        ]
        for key in order:
            f = self.factors.get(key)
            if f is None:
                continue
            lines.append(
                f"| {f.name} | {f.score:.0f}/{f.max_score:.0f} "
                f"| {f.raw_label} | {f.reason} |"
            )

        lines.append("")

        if self.data_note:
            lines.append(f"> {self.data_note}")
            lines.append("")

        lines.append("---")
        lines.append(
            "> 免責聲明：本評分僅供投資研究參考，不構成投資建議。"
            "投資有風險，請審慎評估。"
        )
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main scorer
# ---------------------------------------------------------------------------

class ChipRevenueScorer:
    """
    籌碼強度 × 月營收動能 個股評分器 v2。

    使用 FinMind DataLoader 拉取投信/外資買賣超、成交量與月營收，
    計算五因子複合評分（滿分 100 分）。

    v2 優化要點（基於第二篇文章回測驗證）：
    - 新增投信累計買超量因子（絕對門檻）
    - 新增外資動向因子（投信買+外資賣 = 最佳組合）
    - 營收 YoY 門檻提高至 20%
    - 流動性門檻降低至 300 張
    """

    LOOKBACK_TRADING_DAYS = 40
    LOOKBACK_REVENUE_MONTHS = 15
    ROLLING_WINDOW = 20
    TRUST_ACCUM_WINDOW = 10   # 投信累計視窗（10 日）
    TRUST_ACCUM_THRESHOLD = 15_000  # 投信 10 日累計 > 15 張 (15,000 股)
    LIQUIDITY_THRESHOLD = 300  # 降至 300 張（文章驗證值）

    def __init__(self, api=None):
        if api is not None:
            self.api = api
        else:
            from FinMind.data import DataLoader
            self.api = DataLoader()
            token = os.getenv("FINMIND_API_TOKEN")
            if token:
                try:
                    self.api.login_by_token(api_token=token)
                except Exception:
                    pass

        self._trade_start = (
            datetime.now() - timedelta(days=self.LOOKBACK_TRADING_DAYS)
        ).strftime("%Y-%m-%d")

        self._revenue_start = (
            datetime.now() - timedelta(days=30 * self.LOOKBACK_REVENUE_MONTHS)
        ).strftime("%Y-%m-%d")

    # ------------------------------------------------------------------
    # Data fetching
    # ------------------------------------------------------------------

    def _fetch_institutional(self, stock_id: str) -> pd.DataFrame:
        """取得個股的三大法人買賣超資料"""
        return self.api.taiwan_stock_institutional_investors(
            stock_id=stock_id, start_date=self._trade_start
        )

    def _fetch_daily(self, stock_id: str) -> pd.DataFrame:
        """取得個股日成交資料（OHLCV）"""
        return self.api.taiwan_stock_daily(
            stock_id=stock_id, start_date=self._trade_start
        )

    def _fetch_monthly_revenue(self, stock_id: str) -> pd.DataFrame:
        """取得個股月營收資料"""
        return self.api.taiwan_stock_month_revenue(
            stock_id=stock_id, start_date=self._revenue_start
        )

    # ------------------------------------------------------------------
    # Helper: parse institutional data
    # ------------------------------------------------------------------

    def _parse_institutional(self, inst_df: pd.DataFrame):
        """
        從法人買賣超原始資料中提取投信與外資的每日淨買超。

        Returns
        -------
        trust_daily : DataFrame with columns [date, net_buy]
        foreign_daily : DataFrame with columns [date, net_buy]
        """
        if inst_df.empty:
            empty = pd.DataFrame(columns=["date", "net_buy"])
            return empty, empty

        df = inst_df.copy()
        df["date"] = pd.to_datetime(df["date"])
        df["net_buy"] = df["buy"].astype(float) - df["sell"].astype(float)

        trust = df[df["name"] == "Investment_Trust"]
        foreign = df[df["name"] == "Foreign_Investor"]

        trust_daily = trust.groupby("date")["net_buy"].sum().reset_index()
        foreign_daily = foreign.groupby("date")["net_buy"].sum().reset_index()

        return trust_daily.sort_values("date"), foreign_daily.sort_values("date")

    # ------------------------------------------------------------------
    # Factor 1: 投信籌碼強度 (25 分)
    # ------------------------------------------------------------------

    def _score_chip_intensity(
        self, trust_daily: pd.DataFrame, daily_df: pd.DataFrame
    ) -> FactorDetail:
        """
        投信籌碼強度評分（占比法）。

        trust_intensity = 20 日投信淨買超累計 / 20 日成交量累計

        評分：占比 >5% →25; >3% →21; >1% →16; >0.5% →12; >0% →7; ≤0% →0
        """
        if trust_daily.empty or daily_df.empty:
            return FactorDetail(
                name="投信籌碼強度", score=0, max_score=25,
                raw_value=None, raw_label="無資料",
                reason="無法取得法人或成交量資料",
            )

        daily = daily_df.copy()
        daily["date"] = pd.to_datetime(daily["date"])
        daily = daily.sort_values("date")

        merged = pd.merge(
            trust_daily, daily[["date", "Trading_Volume"]],
            on="date", how="inner"
        )

        if len(merged) < self.ROLLING_WINDOW:
            return FactorDetail(
                name="投信籌碼強度", score=0, max_score=25,
                raw_value=None, raw_label=f"僅 {len(merged)} 天",
                reason=f"交易日不足 {self.ROLLING_WINDOW} 天",
            )

        recent = merged.tail(self.ROLLING_WINDOW)
        total_net = recent["net_buy"].sum()
        total_vol = recent["Trading_Volume"].astype(float).sum()

        if total_vol == 0:
            return FactorDetail(
                name="投信籌碼強度", score=0, max_score=25,
                raw_value=0, raw_label="成交量為 0",
                reason="成交量為零，無法計算",
            )

        intensity = total_net / total_vol
        pct = intensity * 100

        if pct > 5:
            score, reason = 25, "投信極度集中買超"
        elif pct > 3:
            score, reason = 21, "投信強力買超"
        elif pct > 1:
            score, reason = 16, "投信明顯買超"
        elif pct > 0.5:
            score, reason = 12, "投信溫和買超"
        elif pct > 0:
            score, reason = 7, "投信微幅買超"
        else:
            score, reason = 0, "投信賣超或無買超"

        return FactorDetail(
            name="投信籌碼強度", score=score, max_score=25,
            raw_value=intensity, raw_label=f"{pct:+.2f}%",
            reason=f"{reason}（20 日占比 {pct:+.2f}%）",
        )

    # ------------------------------------------------------------------
    # Factor 2: 投信累計買超量 (15 分) — 新增
    # ------------------------------------------------------------------

    def _score_trust_accumulation(
        self, trust_daily: pd.DataFrame
    ) -> FactorDetail:
        """
        投信 10 日累計買超量評分（絕對門檻法）。

        來自第二篇文章的關鍵發現：
        投信 10 日累計買超 > 15 張（15,000 股）是有效的硬門檻。

        評分：>50張 →15; >30張 →12; >15張 →9; >0張 →4; ≤0 →0
        """
        if trust_daily.empty:
            return FactorDetail(
                name="投信累計買超量", score=0, max_score=15,
                raw_value=None, raw_label="無資料",
                reason="無投信買賣超資料",
            )

        if len(trust_daily) < self.TRUST_ACCUM_WINDOW:
            return FactorDetail(
                name="投信累計買超量", score=0, max_score=15,
                raw_value=None,
                raw_label=f"僅 {len(trust_daily)} 天",
                reason=f"交易日不足 {self.TRUST_ACCUM_WINDOW} 天",
            )

        recent = trust_daily.tail(self.TRUST_ACCUM_WINDOW)
        accum = recent["net_buy"].sum()
        accum_lots = accum / 1000  # 轉張

        if accum_lots > 50:
            score, reason = 15, "投信強力鎖碼（>50 張）"
        elif accum_lots > 30:
            score, reason = 12, "投信積極買超（>30 張）"
        elif accum_lots > 15:
            score, reason = 9, "投信持續買超（>15 張門檻）"
        elif accum_lots > 0:
            score, reason = 4, "投信小量買超"
        else:
            score, reason = 0, "投信累計賣超"

        return FactorDetail(
            name="投信累計買超量", score=score, max_score=15,
            raw_value=accum_lots,
            raw_label=f"{accum_lots:+,.0f} 張（10 日）",
            reason=reason,
        )

    # ------------------------------------------------------------------
    # Factor 3: 月營收 YoY (20 分) — 門檻提高至 20%
    # ------------------------------------------------------------------

    def _score_revenue_yoy(self, rev_df: pd.DataFrame) -> FactorDetail:
        """
        月營收年增率評分。門檻提高至 20%（第二篇文章驗證最佳參數）。

        評分：YoY >30% →20; >20% →15; >10% →8; >0% →4; ≤0% →0
        """
        if rev_df.empty or "revenue" not in rev_df.columns:
            return FactorDetail(
                name="月營收 YoY", score=0, max_score=20,
                raw_value=None, raw_label="無資料",
                reason="無法取得月營收資料",
            )

        rev = rev_df.copy()
        rev["date"] = pd.to_datetime(rev["date"])
        rev = rev.sort_values("date")
        rev["revenue"] = rev["revenue"].astype(float)

        if len(rev) < 13:
            return FactorDetail(
                name="月營收 YoY", score=0, max_score=20,
                raw_value=None, raw_label=f"僅 {len(rev)} 月",
                reason="資料不足 13 個月",
            )

        latest = rev.iloc[-1]["revenue"]
        last_year = rev.iloc[-13]["revenue"]

        if last_year is None or last_year == 0:
            return FactorDetail(
                name="月營收 YoY", score=0, max_score=20,
                raw_value=None, raw_label="去年同月無資料",
                reason="去年同月營收為零",
            )

        yoy = (latest - last_year) / abs(last_year) * 100

        if yoy > 30:
            score, reason = 20, "營收爆發成長"
        elif yoy > 20:
            score, reason = 15, "營收強勁成長（>20% 門檻）"
        elif yoy > 10:
            score, reason = 8, "營收穩定成長"
        elif yoy > 0:
            score, reason = 4, "營收微幅成長"
        else:
            score, reason = 0, "營收衰退"

        latest_date = rev.iloc[-1]["date"]
        if isinstance(latest_date, pd.Timestamp):
            latest_date = latest_date.strftime("%Y-%m")

        return FactorDetail(
            name="月營收 YoY", score=score, max_score=20,
            raw_value=yoy / 100,
            raw_label=f"{yoy:+.1f}%（{latest_date}）",
            reason=f"{reason}（YoY {yoy:+.1f}%）",
        )

    # ------------------------------------------------------------------
    # Factor 4: 營收創 12 個月新高 (25 分)
    # ------------------------------------------------------------------

    def _score_revenue_high(self, rev_df: pd.DataFrame) -> FactorDetail:
        """
        營收創 12 個月新高評分。

        rev_high = rev.average(3) == rev.average(3).rolling(12).max()

        評分：創新高 →25; 差距<5% →12; 其他 →0
        """
        if rev_df.empty or "revenue" not in rev_df.columns:
            return FactorDetail(
                name="營收創 12 月新高", score=0, max_score=25,
                raw_value=None, raw_label="無資料",
                reason="無法取得月營收資料",
            )

        rev = rev_df.copy()
        rev["date"] = pd.to_datetime(rev["date"])
        rev = rev.sort_values("date")
        rev["revenue"] = rev["revenue"].astype(float)

        if len(rev) < 12:
            return FactorDetail(
                name="營收創 12 月新高", score=0, max_score=25,
                raw_value=None, raw_label=f"僅 {len(rev)} 月",
                reason="資料不足 12 個月",
            )

        rev["ma3"] = rev["revenue"].rolling(3).mean()
        rev["ma3_12max"] = rev["ma3"].rolling(12).max()

        latest = rev.dropna(subset=["ma3", "ma3_12max"]).iloc[-1]
        ma3_val = latest["ma3"]
        ma3_max = latest["ma3_12max"]

        if ma3_max == 0:
            return FactorDetail(
                name="營收創 12 月新高", score=0, max_score=25,
                raw_value=0, raw_label="營收為 0",
                reason="營收資料異常",
            )

        ratio = ma3_val / ma3_max

        if ratio >= 1.0 - 1e-9:
            score, reason = 25, "✅ 營收創 12 個月新高"
        elif ratio >= 0.95:
            pct_diff = (1 - ratio) * 100
            score, reason = 12, f"接近新高（差 {pct_diff:.1f}%）"
        else:
            pct_diff = (1 - ratio) * 100
            score, reason = 0, f"距新高 {pct_diff:.1f}%"

        return FactorDetail(
            name="營收創 12 月新高", score=score, max_score=25,
            raw_value=ratio,
            raw_label=f"{'是' if ratio >= 1.0 - 1e-9 else '否'}（{ratio:.1%}）",
            reason=reason,
        )

    # ------------------------------------------------------------------
    # Factor 5: 外資動向 (15 分) — 新增
    # ------------------------------------------------------------------

    def _score_foreign_flow(
        self, trust_daily: pd.DataFrame, foreign_daily: pd.DataFrame
    ) -> FactorDetail:
        """
        外資動向評分（反直覺因子）。

        來自第二篇文章的關鍵發現：
        「投信買 + 外資賣」是四象限中未來報酬最佳的組合（中位數 +0.46%）。
        「投信買 + 外資買」反而是最差的（+0.11%），因為共識高的標的已漲過。

        因此當投信在買超時：
        - 外資同時賣超 → 加分（反直覺但回測驗證有效）
        - 外資中性 → 中等分
        - 外資也在買 → 低分（共識已高）
        投信在賣超時 → 外資動向無意義
        """
        if trust_daily.empty:
            return FactorDetail(
                name="外資動向", score=0, max_score=15,
                raw_value=None, raw_label="無資料",
                reason="無投信資料，無法判斷",
            )

        window = self.TRUST_ACCUM_WINDOW

        # 投信 10 日累計
        trust_recent = trust_daily.tail(window)
        trust_accum = trust_recent["net_buy"].sum()

        # 外資 10 日累計
        if foreign_daily.empty or len(foreign_daily) < window:
            return FactorDetail(
                name="外資動向", score=7, max_score=15,
                raw_value=None, raw_label="外資資料不足",
                reason="外資資料不足，給予中性分",
            )

        foreign_recent = foreign_daily.tail(window)
        foreign_accum = foreign_recent["net_buy"].sum()
        foreign_lots = foreign_accum / 1000

        # 投信不在買超 → 此因子無意義
        if trust_accum <= 0:
            return FactorDetail(
                name="外資動向", score=0, max_score=15,
                raw_value=foreign_lots,
                raw_label=f"外資 {foreign_lots:+,.0f} 張",
                reason="投信未買超，外資動向無參考意義",
            )

        # 投信在買超時，判斷外資動向
        if foreign_accum < 0:
            # 投信買 + 外資賣 = 最佳組合
            score = 15
            reason = "🏆 最佳組合：投信買＋外資賣"
        elif abs(foreign_lots) < 50:
            # 外資中性
            score = 10
            reason = "外資中性（投信主導）"
        else:
            # 投信買 + 外資買 = 共識已高
            score = 5
            reason = "投信買＋外資買（共識已高，需留意）"

        return FactorDetail(
            name="外資動向", score=score, max_score=15,
            raw_value=foreign_lots,
            raw_label=f"外資 {foreign_lots:+,.0f} 張（10 日）",
            reason=reason,
        )

    # ------------------------------------------------------------------
    # Liquidity check
    # ------------------------------------------------------------------

    def _check_liquidity(self, daily_df: pd.DataFrame) -> str:
        if daily_df.empty:
            return "無成交量資料，無法判斷流動性"

        daily = daily_df.copy()
        daily["Trading_Volume"] = daily["Trading_Volume"].astype(float)
        recent = daily.tail(self.ROLLING_WINDOW)

        if len(recent) == 0:
            return "交易日不足，無法判斷流動性"

        avg_vol = recent["Trading_Volume"].mean()

        if avg_vol < self.LIQUIDITY_THRESHOLD:
            return (
                f"流動性不足！20 日均量 {avg_vol:,.0f} 張 "
                f"< {self.LIQUIDITY_THRESHOLD} 張門檻"
            )
        return ""

    # ------------------------------------------------------------------
    # Main evaluation
    # ------------------------------------------------------------------

    def evaluate(self, stock_id: str) -> ChipRevenueReport:
        """
        執行完整的籌碼強度 × 月營收動能評估（v2 五因子版）。
        """
        print(f"正在分析 {stock_id}...")

        print("  [1/3] 拉取法人買賣超...")
        inst_df = self._fetch_institutional(stock_id)
        time.sleep(0.3)

        print("  [2/3] 拉取日成交資料...")
        daily_df = self._fetch_daily(stock_id)
        time.sleep(0.3)

        print("  [3/3] 拉取月營收...")
        rev_df = self._fetch_monthly_revenue(stock_id)

        # 解析投信與外資資料
        trust_daily, foreign_daily = self._parse_institutional(inst_df)

        # 五因子評分
        print("  計算五因子評分...")
        factors = {}
        factors["ChipIntensity"] = self._score_chip_intensity(
            trust_daily, daily_df
        )
        factors["TrustAccum"] = self._score_trust_accumulation(trust_daily)
        factors["RevenueYoY"] = self._score_revenue_yoy(rev_df)
        factors["RevenueHigh"] = self._score_revenue_high(rev_df)
        factors["ForeignFlow"] = self._score_foreign_flow(
            trust_daily, foreign_daily
        )

        total = sum(f.score for f in factors.values())

        liquidity_warning = self._check_liquidity(daily_df)

        report = ChipRevenueReport(
            stock_id=stock_id,
            analysis_date=datetime.now().strftime("%Y-%m-%d"),
            total_score=total,
            factors=factors,
            liquidity_warning=liquidity_warning,
            data_note=(
                "資料來源：FinMind (finmindtrade.com)。"
                "策略參考：FinLab「投信買超＋營收動能」（年化 33.9%, Sharpe 1.11）。"
            ),
        )

        print(
            f"  完成！總分：{total:.0f} / 100 "
            f"— {report.rating_emoji} {report.rating}"
        )
        return report

    def batch_evaluate(
        self, stock_ids: List[str], delay: float = 1.0
    ) -> List[ChipRevenueReport]:
        """批量評分多檔個股，按總分降序排列。"""
        reports = []
        for i, sid in enumerate(stock_ids):
            report = self.evaluate(sid)
            reports.append(report)
            if i < len(stock_ids) - 1:
                time.sleep(delay)

        reports.sort(key=lambda r: r.total_score, reverse=True)
        return reports
