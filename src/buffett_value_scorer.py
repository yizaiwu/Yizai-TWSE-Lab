# -*- coding: utf-8 -*-
"""
巴菲特價值投資指標評分模組 (Buffett Value Investment Scorer)

使用 FinMind API 查詢近 10 年財務數據，依據 6 項指標進行評分（滿分 6 分）：
  1. EPS 穩定/成長 → 1 分
  2. Free Cash Flow 為正 → 1 分
  3. ROIC > 10% → 1 分
  4. 負債比 < 0.5 → 1 分
  5. Net Margin > 20% → 1 分 / > 10% 或持續成長 → 0.5 分
  6. 近 10 年都有配息 → 1 分
"""

import os
import sys
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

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
class IndicatorDetail:
    """單項指標的評分細節"""
    name: str
    score: float
    max_score: float
    passed: bool
    reason: str
    yearly_values: Dict[int, float] = field(default_factory=dict)


@dataclass
class BuffettReport:
    """巴菲特價值投資評估報告"""
    stock_id: str
    analysis_date: str
    total_score: float
    max_score: float = 6.0
    indicators: Dict[str, IndicatorDetail] = field(default_factory=dict)
    rating: str = ""
    data_note: str = ""

    def __post_init__(self):
        if self.total_score >= 5.0:
            self.rating = "A (優質價值股)"
        elif self.total_score >= 4.0:
            self.rating = "B (良好)"
        elif self.total_score >= 3.0:
            self.rating = "C (普通)"
        else:
            self.rating = "D (不符合價值投資標準)"

    def to_markdown(self) -> str:
        """產出 Markdown 格式的評分報告"""
        lines = []
        lines.append(f"## 巴菲特價值投資指標 — {self.stock_id}")
        lines.append(f"**分析日期**：{self.analysis_date}")
        lines.append(f"**綜合評分**：**{self.total_score:.1f}** / {self.max_score:.1f} 分")
        lines.append(f"**評級**：{self.rating}")
        lines.append("")

        lines.append("| # | 指標 | 得分 | 結果 | 說明 |")
        lines.append("|---|------|:----:|:----:|------|")

        order = ["EPS", "FCF", "ROIC", "DebtRatio", "NetMargin", "Dividend"]
        for idx, key in enumerate(order, 1):
            ind = self.indicators.get(key)
            if ind is None:
                continue
            icon = "PASS" if ind.passed else ("PARTIAL" if ind.score > 0 else "FAIL")
            lines.append(
                f"| {idx} | {ind.name} | {ind.score:.1f}/{ind.max_score:.1f} "
                f"| {icon} | {ind.reason} |"
            )

        lines.append("")

        # 顯示各指標的年度數值
        for key in order:
            ind = self.indicators.get(key)
            if ind and ind.yearly_values:
                lines.append(f"### {ind.name} 年度數值")
                lines.append("| 年度 | 數值 |")
                lines.append("|------|------|")
                for year in sorted(ind.yearly_values.keys()):
                    val = ind.yearly_values[year]
                    if key in ("ROIC", "NetMargin", "DebtRatio"):
                        lines.append(f"| {year} | {val:.2%} |")
                    elif key == "FCF":
                        lines.append(f"| {year} | {val:,.0f} |")
                    else:
                        lines.append(f"| {year} | {val:.2f} |")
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
# Helper: aggregate quarterly financial data to annual
# ---------------------------------------------------------------------------

def _quarterly_to_annual(
    df: pd.DataFrame,
    type_name: str,
    agg: str = "last",
) -> Dict[int, float]:
    """
    將季度財務資料彙總為年度數值。

    Parameters
    ----------
    df : DataFrame
        含 date, type, value 欄位的 FinMind 財報 DataFrame。
    type_name : str
        要篩選的會計科目名稱 (e.g. "EPS")。
    agg : str
        彙總方式：
        - "last"  取年度最後一季（適用 EPS 累計值、負債比等時點值）
        - "sum"   季度相加（適用單季 Revenue 加總等）
        - "mean"  年度平均

    Returns
    -------
    Dict[int, float] : {年度: 數值}
    """
    subset = df[df["type"] == type_name].copy()
    if subset.empty:
        return {}

    subset["date"] = pd.to_datetime(subset["date"])
    subset["year"] = subset["date"].dt.year
    subset = subset.sort_values("date")

    if agg == "last":
        annual = subset.groupby("year")["value"].last()
    elif agg == "sum":
        annual = subset.groupby("year")["value"].sum()
    elif agg == "mean":
        annual = subset.groupby("year")["value"].mean()
    else:
        annual = subset.groupby("year")["value"].last()

    return annual.to_dict()


# ---------------------------------------------------------------------------
# Main scorer
# ---------------------------------------------------------------------------

class BuffettValueScorer:
    """
    巴菲特價值投資指標評分器。

    使用 FinMind DataLoader 拉取近 10 年財務資料並進行 6 項指標評分。
    """

    # 查詢起始年：往前推 11 年以確保有完整 10 個年度
    LOOKBACK_YEARS = 11

    def __init__(self, api=None):
        """
        Parameters
        ----------
        api : FinMind DataLoader instance, optional
            若未提供，會自動建立並嘗試從環境變數載入 token。
        """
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
                    pass  # token 無效時以匿名模式繼續

        self._start_date = (
            datetime.now() - timedelta(days=365 * self.LOOKBACK_YEARS)
        ).strftime("%Y-%m-%d")

    # ------------------------------------------------------------------
    # Data fetching
    # ------------------------------------------------------------------

    def _fetch_financial_statement(self, stock_id: str) -> pd.DataFrame:
        return self.api.taiwan_stock_financial_statement(
            stock_id=stock_id, start_date=self._start_date
        )

    def _fetch_balance_sheet(self, stock_id: str) -> pd.DataFrame:
        return self.api.taiwan_stock_balance_sheet(
            stock_id=stock_id, start_date=self._start_date
        )

    def _fetch_cash_flow(self, stock_id: str) -> pd.DataFrame:
        return self.api.taiwan_stock_cash_flows_statement(
            stock_id=stock_id, start_date=self._start_date
        )

    def _fetch_dividend(self, stock_id: str) -> pd.DataFrame:
        return self.api.taiwan_stock_dividend(
            stock_id=stock_id, start_date=self._start_date
        )

    # ------------------------------------------------------------------
    # Scoring functions
    # ------------------------------------------------------------------

    def _score_eps(self, fin_df: pd.DataFrame) -> IndicatorDetail:
        """
        EPS 評分：近 10 年穩定或持續成長 → 1 分。

        判斷邏輯：
        - FinMind 的 EPS 為單季值，加總四季得年度 EPS
        - 計算年度間 EPS 變動，若下降年數 <= 2 且整體趨勢向上 → 穩定成長
        """
        yearly = _quarterly_to_annual(fin_df, "EPS", agg="sum")

        years = sorted(yearly.keys())[-10:]
        yearly = {y: yearly[y] for y in years}

        if len(yearly) < 5:
            return IndicatorDetail(
                name="EPS 穩定成長",
                score=0, max_score=1, passed=False,
                reason=f"資料不足（僅 {len(yearly)} 年）",
                yearly_values=yearly,
            )

        values = [yearly[y] for y in years]
        
        # 判斷長期趨勢：將資料分為前半與後半，比較平均值
        half = len(values) // 2
        first_half_avg = sum(values[:half]) / half
        second_half_avg = sum(values[half:]) / (len(values) - half)
        
        # 計算衰退年數 (忽略最後一年若為當前年度且數值下降，因可能資料未完整)
        decline_count = 0
        from datetime import datetime
        current_year = datetime.now().year
        for i in range(1, len(years)):
            if values[i] < values[i-1]:
                if years[i] == current_year:
                    continue # 忽略當前未完成年度的衰退
                decline_count += 1

        # 條件：後半段平均 > 前半段平均 (長期趨勢向上)，且真正衰退年數 <= 3
        if second_half_avg > first_half_avg and decline_count <= 3:
            return IndicatorDetail(
                name="EPS 穩定成長",
                score=1, max_score=1, passed=True,
                reason=f"長期趨勢向上 (後半平均 {second_half_avg:.1f} > 前半 {first_half_avg:.1f})，衰退 {decline_count} 年",
                yearly_values=yearly,
            )
        else:
            return IndicatorDetail(
                name="EPS 穩定成長",
                score=0, max_score=1, passed=False,
                reason=f"未達長期成長標準或衰退過多 ({decline_count} 年)",
                yearly_values=yearly,
            )

    def _score_fcf(self, cf_df: pd.DataFrame) -> IndicatorDetail:
        """
        Free Cash Flow 評分：近 10 年皆為正 → 1 分。

        FCF = 營業現金流 + 投資現金流（投資現金流通常為負）
        """
        op_yearly = _quarterly_to_annual(
            cf_df, "CashFlowsFromOperatingActivities", agg="sum"
        )
        inv_yearly = _quarterly_to_annual(
            cf_df, "CashProvidedByInvestingActivities", agg="sum"
        )

        # 合併計算 FCF
        all_years = sorted(set(op_yearly.keys()) & set(inv_yearly.keys()))[-10:]
        fcf_yearly = {}
        for y in all_years:
            fcf_yearly[y] = op_yearly[y] + inv_yearly[y]

        if len(fcf_yearly) < 5:
            return IndicatorDetail(
                name="自由現金流 (FCF)",
                score=0, max_score=1, passed=False,
                reason=f"資料不足（僅 {len(fcf_yearly)} 年）",
                yearly_values=fcf_yearly,
            )

        negative_years = [y for y, v in fcf_yearly.items() if v < 0]

        if len(negative_years) == 0:
            return IndicatorDetail(
                name="自由現金流 (FCF)",
                score=1, max_score=1, passed=True,
                reason=f"近 {len(fcf_yearly)} 年 FCF 皆為正",
                yearly_values=fcf_yearly,
            )
        else:
            return IndicatorDetail(
                name="自由現金流 (FCF)",
                score=0, max_score=1, passed=False,
                reason=f"有 {len(negative_years)} 年 FCF 為負（{', '.join(map(str, negative_years))}）",
                yearly_values=fcf_yearly,
            )

    def _score_roic(
        self, fin_df: pd.DataFrame, bs_df: pd.DataFrame
    ) -> IndicatorDetail:
        """
        ROIC 評分：近 10 年皆 > 10% → 1 分。

        ROIC = NOPAT / Invested Capital
        NOPAT = OperatingIncome × (1 - 有效稅率)
        Invested Capital = Equity + LongtermBorrowings - CashAndCashEquivalents
        """
        oi_yearly = _quarterly_to_annual(fin_df, "OperatingIncome", agg="sum")
        tax_yearly = _quarterly_to_annual(fin_df, "TAX", agg="sum")
        pretax_yearly = _quarterly_to_annual(fin_df, "PreTaxIncome", agg="sum")

        eq_yearly = _quarterly_to_annual(bs_df, "Equity", agg="last")
        ltb_yearly = _quarterly_to_annual(bs_df, "LongtermBorrowings", agg="last")
        cash_yearly = _quarterly_to_annual(
            bs_df, "CashAndCashEquivalents", agg="last"
        )

        all_years = sorted(
            set(oi_yearly.keys())
            & set(eq_yearly.keys())
            & set(pretax_yearly.keys())
        )[-10:]

        roic_yearly: Dict[int, float] = {}
        for y in all_years:
            oi = oi_yearly.get(y, 0)
            tax = abs(tax_yearly.get(y, 0))
            pretax = pretax_yearly.get(y, 0)

            # 計算有效稅率
            if pretax != 0:
                effective_tax_rate = tax / abs(pretax)
            else:
                effective_tax_rate = 0.2  # 預設 20%

            nopat = oi * (1 - effective_tax_rate)

            equity = eq_yearly.get(y, 0)
            ltb = ltb_yearly.get(y, 0)
            cash_eq = cash_yearly.get(y, 0)
            invested_capital = equity + ltb - cash_eq

            if invested_capital > 0:
                roic_yearly[y] = nopat / invested_capital
            else:
                roic_yearly[y] = 0

        if len(roic_yearly) < 5:
            return IndicatorDetail(
                name="ROIC (資本回報率)",
                score=0, max_score=1, passed=False,
                reason=f"資料不足（僅 {len(roic_yearly)} 年）",
                yearly_values=roic_yearly,
            )

        below_threshold = [y for y, v in roic_yearly.items() if v < 0.10]

        if len(below_threshold) == 0:
            return IndicatorDetail(
                name="ROIC (資本回報率)",
                score=1, max_score=1, passed=True,
                reason=f"近 {len(roic_yearly)} 年 ROIC 皆 > 10%",
                yearly_values=roic_yearly,
            )
        else:
            return IndicatorDetail(
                name="ROIC (資本回報率)",
                score=0, max_score=1, passed=False,
                reason=f"有 {len(below_threshold)} 年 ROIC < 10%（{', '.join(map(str, below_threshold))}）",
                yearly_values=roic_yearly,
            )

    def _score_debt_ratio(self, bs_df: pd.DataFrame) -> IndicatorDetail:
        """
        負債比評分：近 1 年 < 0.5 → 1 分。

        負債比 = Liabilities / TotalAssets
        """
        liab_yearly = _quarterly_to_annual(bs_df, "Liabilities", agg="last")
        ta_yearly = _quarterly_to_annual(bs_df, "TotalAssets", agg="last")

        all_years = sorted(
            set(liab_yearly.keys()) & set(ta_yearly.keys())
        )

        ratio_yearly: Dict[int, float] = {}
        for y in all_years:
            ta = ta_yearly[y]
            if ta > 0:
                ratio_yearly[y] = liab_yearly[y] / ta
            else:
                ratio_yearly[y] = 0

        if not ratio_yearly:
            return IndicatorDetail(
                name="負債比",
                score=0, max_score=1, passed=False,
                reason="無資料",
                yearly_values=ratio_yearly,
            )

        latest_year = max(ratio_yearly.keys())
        latest_ratio = ratio_yearly[latest_year]

        # 只保留最近 10 年用於顯示
        display_years = sorted(ratio_yearly.keys())[-10:]
        display = {y: ratio_yearly[y] for y in display_years}

        if latest_ratio < 0.5:
            return IndicatorDetail(
                name="負債比",
                score=1, max_score=1, passed=True,
                reason=f"{latest_year} 年負債比 {latest_ratio:.2%} < 50%",
                yearly_values=display,
            )
        else:
            return IndicatorDetail(
                name="負債比",
                score=0, max_score=1, passed=False,
                reason=f"{latest_year} 年負債比 {latest_ratio:.2%} >= 50%",
                yearly_values=display,
            )

    def _score_net_margin(self, fin_df: pd.DataFrame) -> IndicatorDetail:
        """
        Net Margin 評分：
        - > 20% → 1 分
        - > 10% 或近年持續成長 → 0.5 分
        - 否則 → 0 分

        Net Margin = IncomeAfterTaxes / Revenue
        """
        ni_yearly = _quarterly_to_annual(
            fin_df, "IncomeAfterTaxes", agg="sum"
        )
        rev_yearly = _quarterly_to_annual(fin_df, "Revenue", agg="sum")

        all_years = sorted(
            set(ni_yearly.keys()) & set(rev_yearly.keys())
        )[-10:]

        nm_yearly: Dict[int, float] = {}
        for y in all_years:
            rev = rev_yearly[y]
            if rev > 0:
                nm_yearly[y] = ni_yearly[y] / rev
            else:
                nm_yearly[y] = 0

        if len(nm_yearly) < 3:
            return IndicatorDetail(
                name="淨利率 (Net Margin)",
                score=0, max_score=1, passed=False,
                reason=f"資料不足（僅 {len(nm_yearly)} 年）",
                yearly_values=nm_yearly,
            )

        values = [nm_yearly[y] for y in sorted(nm_yearly.keys())]
        latest_nm = values[-1]
        avg_nm = sum(values) / len(values)

        # 判斷近年是否持續成長（最近 3 年）
        recent = values[-3:]
        trending_up = all(recent[i] >= recent[i - 1] for i in range(1, len(recent)))

        if avg_nm > 0.20:
            return IndicatorDetail(
                name="淨利率 (Net Margin)",
                score=1, max_score=1, passed=True,
                reason=f"平均淨利率 {avg_nm:.2%} > 20%",
                yearly_values=nm_yearly,
            )
        elif avg_nm > 0.10 or trending_up:
            reason_parts = []
            if avg_nm > 0.10:
                reason_parts.append(f"平均淨利率 {avg_nm:.2%} > 10%")
            if trending_up:
                reason_parts.append("近年持續成長")
            return IndicatorDetail(
                name="淨利率 (Net Margin)",
                score=0.5, max_score=1, passed=False,
                reason="；".join(reason_parts),
                yearly_values=nm_yearly,
            )
        else:
            return IndicatorDetail(
                name="淨利率 (Net Margin)",
                score=0, max_score=1, passed=False,
                reason=f"平均淨利率 {avg_nm:.2%}，未達門檻",
                yearly_values=nm_yearly,
            )

    def _score_dividend(self, div_df: pd.DataFrame) -> IndicatorDetail:
        """
        股息評分：近 10 年每年都有配息 → 1 分。

        使用 CashEarningsDistribution（盈餘分配之現金股利）判斷。
        """
        if div_df.empty or "CashEarningsDistribution" not in div_df.columns:
            return IndicatorDetail(
                name="連續配息",
                score=0, max_score=1, passed=False,
                reason="無股利資料",
            )

        div_df = div_df.copy()
        div_df["date"] = pd.to_datetime(div_df["date"])
        div_df["year"] = div_df["date"].dt.year

        # 依年度彙總現金股利
        annual_div = div_df.groupby("year")["CashEarningsDistribution"].sum()
        yearly_values = annual_div.to_dict()

        # 只看最近 10 年
        current_year = datetime.now().year
        target_years = list(range(current_year - 10, current_year))
        covered_years = [y for y in target_years if y in yearly_values and yearly_values[y] > 0]
        missing_years = [y for y in target_years if y not in covered_years]

        # 保留最近 10 年的數值用於顯示
        display = {y: yearly_values.get(y, 0) for y in target_years if y in yearly_values}

        if len(missing_years) == 0:
            return IndicatorDetail(
                name="連續配息",
                score=1, max_score=1, passed=True,
                reason=f"近 10 年（{target_years[0]}~{target_years[-1]}）每年皆有配息",
                yearly_values=display,
            )
        else:
            return IndicatorDetail(
                name="連續配息",
                score=0, max_score=1, passed=False,
                reason=f"有 {len(missing_years)} 年未配息（{', '.join(map(str, missing_years))}）",
                yearly_values=display,
            )

    # ------------------------------------------------------------------
    # Main evaluation
    # ------------------------------------------------------------------

    def evaluate(self, stock_id: str) -> BuffettReport:
        """
        執行完整的巴菲特價值投資評估。

        Parameters
        ----------
        stock_id : str
            股票代號（如 "2330"）

        Returns
        -------
        BuffettReport
        """
        print(f"正在分析 {stock_id}...")

        # 拉取資料
        print("  [1/4] 拉取損益表...")
        fin_df = self._fetch_financial_statement(stock_id)

        print("  [2/4] 拉取資產負債表...")
        bs_df = self._fetch_balance_sheet(stock_id)

        print("  [3/4] 拉取現金流量表...")
        cf_df = self._fetch_cash_flow(stock_id)

        print("  [4/4] 拉取股利資料...")
        div_df = self._fetch_dividend(stock_id)

        # 評分
        print("  計算 6 項指標...")
        indicators = {}
        indicators["EPS"] = self._score_eps(fin_df)
        indicators["FCF"] = self._score_fcf(cf_df)
        indicators["ROIC"] = self._score_roic(fin_df, bs_df)
        indicators["DebtRatio"] = self._score_debt_ratio(bs_df)
        indicators["NetMargin"] = self._score_net_margin(fin_df)
        indicators["Dividend"] = self._score_dividend(div_df)

        total = sum(ind.score for ind in indicators.values())

        report = BuffettReport(
            stock_id=stock_id,
            analysis_date=datetime.now().strftime("%Y-%m-%d"),
            total_score=total,
            indicators=indicators,
            data_note="資料來源：FinMind (finmindtrade.com)；財報為累計值，以各年度最後一季為年度數值。",
        )

        print(f"  完成！總分：{total:.1f} / 6.0 — {report.rating}")
        return report
