# -*- coding: utf-8 -*-
"""
Taiwan Stock Multi-Factor Momentum Strategy Model (台股多因子動能評分與選股模型)
Author: Yizai-TWSE-Lab
Description:
    四維共振（技術價格 + 爆量突破 + 法人籌碼 + 營收成長）100 分制量化動能模型，
    整合買前風控一票否決機制、動能評級與進出場紀律。
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
import datetime
import sys

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


@dataclass
class MomentumDimensionScore:
    name: str
    weight: float
    raw_score: float
    max_score: float
    rating: str
    highlights: List[str] = field(default_factory=list)


@dataclass
class RiskScanResult:
    is_attention: bool = False       # 注意股
    is_disposition: bool = False     # 處置股
    is_suspended: bool = False       # 停資停券/暫停交易
    margin_ratio_risk: bool = False  # 融資失控/高風險
    risk_summary: str = "正常"
    passed: bool = True


@dataclass
class MomentumReport:
    symbol: str
    name: str
    analysis_date: str
    current_price: float
    total_score: float
    rating: str
    action_suggestion: str
    dimensions: Dict[str, MomentumDimensionScore]
    risk_scan: RiskScanResult
    entry_price_plan: str
    take_profit_plan: str
    trailing_stop_plan: str
    stop_loss_plan: str

    def to_markdown(self) -> str:
        lines = []
        lines.append(f"## 🚀 {self.name}({self.symbol}) 多因子動能分析報告\n")
        lines.append(f"**分析日期**：{self.analysis_date}")
        lines.append(f"**當前股價**：{self.current_price:,.2f} 元")
        lines.append(f"**動能綜合評分**：**{self.total_score:.1f} / 100 分**（評級：{self.rating}）")
        lines.append(f"**核心操作建議**：**{self.action_suggestion}**\n")
        
        lines.append("### 1. 📊 動能因子雷達評分表")
        lines.append("| 動能維度 | 權重 | 本股表現摘要 | 得分 / 滿分 | 評級 |")
        lines.append("|---------|------|-------------|------------|------|")
        for dim_key, dim in self.dimensions.items():
            hl_str = "; ".join(dim.highlights) if dim.highlights else "無特殊項目"
            lines.append(f"| {dim.name} | {int(dim.weight * 100)}% | {hl_str} | {dim.raw_score:.1f} / {dim.max_score:.1f} | {dim.rating} |")
        lines.append(f"| **動能總分** | **100%** | **{self.action_suggestion}** | **{self.total_score:.1f} / 100.0** | **{self.rating}** |\n")

        lines.append("### 2. 🛡️ 買前風險與流動性掃描")
        att_status = "❌ 列入注意" if self.risk_scan.is_attention else "✅ 正常"
        disp_status = "❌ 列入處置(分盤)" if self.risk_scan.is_disposition else "✅ 正常"
        susp_status = "❌ 停資停券" if self.risk_scan.is_suspended else "✅ 正常"
        gate_status = "🟢 通過風控門檻" if self.risk_scan.passed else "🔴 未通過風控（一票否決禁止進場）"
        lines.append(f"- **注意股票**：{att_status}")
        lines.append(f"- **處置股票**：{disp_status}")
        lines.append(f"- **停資停券**：{susp_status}")
        lines.append(f"- **風控結論**：{gate_status}\n")

        lines.append("### 3. 🎯 進出場與風控計畫")
        lines.append(f"- **建議進場**：{self.entry_price_plan}")
        lines.append(f"- **波段停利**：{self.take_profit_plan}")
        lines.append(f"- **移動停利**：{self.trailing_stop_plan}")
        lines.append(f"- **嚴格停損**：🔴 **{self.stop_loss_plan}**\n")

        lines.append("---")
        lines.append("> ⚠️ 免責聲明：本分析報告僅供量化研究與學術探討，不構成任何投資買賣建議。動能飆股波動劇烈，請嚴格執行停損紀律。")
        lines.append("> 📅 資料來源：TWSE/TPEx 官方公開資訊\n")
        return "\n".join(lines)

    def to_html(self) -> str:
        tech_dim = self.dimensions.get("tech")
        vol_dim = self.dimensions.get("volume")
        inst_dim = self.dimensions.get("institutional")
        rev_dim = self.dimensions.get("revenue")

        score_color = "#d64541" if self.total_score >= 75 else "#f0a020" if self.total_score >= 60 else "#26a65b"
        
        att_status = "❌ 列入注意" if self.risk_scan.is_attention else "✅ 正常"
        disp_status = "❌ 列入處置(分盤交易)" if self.risk_scan.is_disposition else "✅ 正常"
        susp_status = "❌ 停資停券" if self.risk_scan.is_suspended else "✅ 正常"
        gate_status = "🟢 通過風控門檻" if self.risk_scan.passed else "🔴 未通過風控（一票否決禁止進場）"

        html_template = f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{self.symbol} {self.name} - 多因子動能分析報告</title>
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ font-family:"Microsoft JhengHei","PingFang TC","Segoe UI",sans-serif; background:#f4f6fa; color:#2c3e50; line-height:1.65; transition: background 0.3s, color 0.3s; }}
  .wrap {{ max-width:980px; margin:0 auto; padding:24px 16px 60px; position:relative; }}
  header {{ position:relative; background:linear-gradient(135deg,#1a2a4a,#2c5aa0); color:#fff; border-radius:14px; padding:28px 30px; margin-bottom:20px; transition: all 0.3s; }}
  header h1 {{ font-size:24px; margin-bottom:6px; padding-right: 120px; }}
  header .sub {{ color:#cfe0ff; font-size:14px; }}
  .controls {{ position: absolute; top: 28px; right: 30px; display: flex; gap: 8px; }}
  .controls button {{ background: rgba(255,255,255,0.2); border: 1px solid rgba(255,255,255,0.4); color: #fff; padding: 4px 10px; border-radius: 6px; cursor: pointer; font-size: 14px; transition: all 0.2s; }}
  .controls button:hover {{ background: rgba(255,255,255,0.4); }}
  .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:12px; margin-bottom:20px; }}
  .kpi {{ background:#fff; border-radius:12px; padding:16px 18px; box-shadow:0 1px 4px rgba(0,0,0,.06); transition: all 0.3s; }}
  .kpi .label {{ font-size:12px; color:#7f8c8d; transition: color 0.3s; }}
  .kpi .value {{ font-size:24px; font-weight:700; margin-top:2px; }}
  .kpi .note {{ font-size:11px; color:#95a5a6; transition: color 0.3s; }}
  .card {{ background:#fff; border-radius:12px; padding:22px 24px; margin-bottom:18px; box-shadow:0 1px 4px rgba(0,0,0,.06); transition: all 0.3s; }}
  .card h2 {{ font-size:18px; margin-bottom:14px; color:#1a2a4a; border-left:4px solid #2c5aa0; padding-left:10px; transition: color 0.3s; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th {{ background:#eef2f8; color:#34495e; text-align:left; padding:8px 10px; font-weight:600; transition: all 0.3s; }}
  td {{ padding:7px 10px; border-bottom:1px solid #eef0f4; transition: border-color 0.3s; }}
  tr:hover td {{ background:#f8fafd; }}
  ul {{ padding-left:22px; }}
  li {{ margin-bottom:6px; }}
  .foot {{ color:#95a5a6; font-size:12px; text-align:center; margin-top:24px; transition: color 0.3s; line-height:1.8; }}
  .highlight {{ color: #d64541; font-weight: bold; }}
  
  /* Dark Mode Styles */
  body.dark-mode {{ background: #121212; color: #e0e0e0; }}
  body.dark-mode .kpi, body.dark-mode .card {{ background: #1e1e1e; box-shadow: 0 1px 4px rgba(255,255,255,0.05); }}
  body.dark-mode header {{ background: linear-gradient(135deg,#0d1627,#1a3660); }}
  body.dark-mode .kpi .label, body.dark-mode .kpi .note {{ color: #888; }}
  body.dark-mode .card h2 {{ color: #cfe0ff; border-left-color: #5b8bdc; }}
  body.dark-mode th {{ background: #2c2c2c; color: #e0e0e0; }}
  body.dark-mode td {{ border-bottom-color: #333; }}
  body.dark-mode tr:hover td {{ background: #2a2a2a; }}
  body.dark-mode .foot {{ color: #777; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>🚀 {self.symbol} {self.name} — 多因子動能分析報告</h1>
    <div class="sub">分析日期: {self.analysis_date} · 評級: {self.rating}</div>
    <div class="controls">
      <button onclick="toggleTheme()" title="切換深色/淺色主題">🌗</button>
      <button onclick="changeFontSize(-1)" title="縮小字型">A-</button>
      <button onclick="changeFontSize(1)" title="放大字型">A+</button>
    </div>
  </header>

  <div class="kpis">
    <div class="kpi"><div class="label">當前股價</div><div class="value">{self.current_price:,.2f}</div><div class="note">新台幣 (TWD)</div></div>
    <div class="kpi"><div class="label">動能總分</div><div class="value" style="color: {score_color}">{self.total_score:.1f}</div><div class="note">滿分 100</div></div>
    <div class="kpi"><div class="label">技術({int(tech_dim.weight*100)}%)</div><div class="value">{tech_dim.raw_score:.1f}</div><div class="note">{tech_dim.rating}</div></div>
    <div class="kpi"><div class="label">量能({int(vol_dim.weight*100)}%)</div><div class="value">{vol_dim.raw_score:.1f}</div><div class="note">{vol_dim.rating}</div></div>
    <div class="kpi"><div class="label">法人({int(inst_dim.weight*100)}%)</div><div class="value">{inst_dim.raw_score:.1f}</div><div class="note">{inst_dim.rating}</div></div>
    <div class="kpi"><div class="label">營收({int(rev_dim.weight*100)}%)</div><div class="value">{rev_dim.raw_score:.1f}</div><div class="note">{rev_dim.rating}</div></div>
  </div>

  <div class="card">
    <h2>📊 動能因子雷達評分</h2>
    <table>
      <tr><th>動能維度</th><th>權重</th><th>本股表現摘要</th><th>得分 / 滿分</th><th>評級</th></tr>"""
        
        for dim_key, dim in self.dimensions.items():
            hl_str = "; ".join(dim.highlights) if dim.highlights else "無特殊項目"
            html_template += f"\n      <tr><td>{dim.name}</td><td>{int(dim.weight * 100)}%</td><td>{hl_str}</td><td>{dim.raw_score:.1f} / {dim.max_score:.1f}</td><td>{dim.rating}</td></tr>"

        html_template += f"""
      <tr><td><b>動能總分</b></td><td><b>100%</b></td><td><b>{self.action_suggestion}</b></td><td><b style="color: {score_color}">{self.total_score:.1f} / 100.0</b></td><td><b>{self.rating}</b></td></tr>
    </table>
  </div>

  <div class="card">
    <h2>🛡️ 買前風險與流動性掃描</h2>
    <ul>
      <li><b>注意股票</b>：{att_status}</li>
      <li><b>處置股票</b>：{disp_status}</li>
      <li><b>停資停券</b>：{susp_status}</li>
      <li><b>風控結論</b>：{gate_status}</li>
    </ul>
  </div>

  <div class="card">
    <h2>🎯 進出場與風控計畫</h2>
    <ul>
      <li><b>建議進場</b>：{self.entry_price_plan}</li>
      <li><b>波段停利</b>：{self.take_profit_plan}</li>
      <li><b>移動停利</b>：{self.trailing_stop_plan}</li>
      <li><b class="highlight">嚴格停損：{self.stop_loss_plan}</b></li>
    </ul>
  </div>

  <div class="foot">
    本報告由 Yizai-TWSE-Lab 自動產生，僅供量化研究與學術探討，不構成任何投資買賣建議。動能飆股波動劇烈，請嚴格執行停損紀律。<br>
    資料來源：TWSE/TPEx 官方公開資訊 · <b>Made with ❤️ by 乙仔</b>
  </div>
</div>
<script>
  let zoomLevel = 1.0;
  function changeFontSize(step) {{
    zoomLevel += step * 0.1;
    if (zoomLevel < 0.8) zoomLevel = 0.8;
    if (zoomLevel > 1.5) zoomLevel = 1.5;
    document.body.style.zoom = zoomLevel;
  }}
  function toggleTheme() {{
    document.body.classList.toggle('dark-mode');
  }}
</script>
</body>
</html>"""
        return html_template


class TaiwanMomentumModel:
    """
    台股多因子動能評分核心模型
    滿分 100 分：
      - 技術價格動能 (30 分)
      - 量能爆發動能 (20 分)
      - 法人籌碼動能 (25 分)
      - 營收成長動能 (25 分)
    """

    @staticmethod
    def evaluate_technical(
        current_price: float,
        ma5: float,
        ma20: float,
        ma60: float,
        high_20d: float,
        high_60d: float,
        return_20d_pct: float = 0.0,
    ) -> MomentumDimensionScore:
        score = 0.0
        max_score = 30.0
        highlights = []

        # 1. 均線排列 (15 分)
        if current_price > ma5 > ma20 > ma60:
            score += 15.0
            highlights.append("多頭排列(股價>5MA>20MA>60MA)")
        elif current_price > ma20 and ma20 > ma60:
            score += 11.0
            highlights.append("站上月季線(股價>20MA>60MA)")
        elif current_price > ma20:
            score += 7.0
            highlights.append("站上月線")
        else:
            score += 0.0
            highlights.append("跌破月線弱勢")

        # 2. 價格突破與高點位置 (15 分)
        if current_price >= high_60d * 0.98:
            score += 15.0
            highlights.append("創 60 日季新高")
        elif current_price >= high_20d * 0.98:
            score += 10.0
            highlights.append("創 20 日月新高")
        elif current_price >= high_20d * 0.92:
            score += 6.0
            highlights.append("高檔強勢整理")
        else:
            score += 2.0
            highlights.append("低檔整理")

        # 評級
        if score >= 25:
            rating = "🟢 極強技術動能"
        elif score >= 18:
            rating = "🟢 強勢多頭"
        elif score >= 12:
            rating = "🟡 震盪整理"
        else:
            rating = "🔴 技術面偏弱"

        return MomentumDimensionScore(
            name="📈 技術價格動能",
            weight=0.30,
            raw_score=score,
            max_score=max_score,
            rating=rating,
            highlights=highlights,
        )

    @staticmethod
    def evaluate_volume(
        today_volume: float,
        ma20_volume: float,
        avg_amount_ntd: float,
    ) -> MomentumDimensionScore:
        score = 0.0
        max_score = 20.0
        highlights = []

        # 1. 量增倍數 (12 分)
        vol_ratio = (today_volume / ma20_volume) if ma20_volume > 0 else 1.0
        if vol_ratio >= 2.0:
            score += 12.0
            highlights.append(f"爆量突破 (量比 20MA {vol_ratio:.1f}x)")
        elif vol_ratio >= 1.5:
            score += 9.0
            highlights.append(f"帶量攻擊 (量比 20MA {vol_ratio:.1f}x)")
        elif vol_ratio >= 1.0:
            score += 6.0
            highlights.append(f"量能溫和 (量比 20MA {vol_ratio:.1f}x)")
        else:
            score += 2.0
            highlights.append(f"量能偏縮 (量比 20MA {vol_ratio:.1f}x)")

        # 2. 流動性基礎 (8 分)
        if avg_amount_ntd >= 30_000_000 or today_volume >= 3000:
            score += 8.0
            highlights.append("高流動性 (日額>3,000萬)")
        elif avg_amount_ntd >= 10_000_000 or today_volume >= 1000:
            score += 5.0
            highlights.append("流動性合格 (日額>1,000萬)")
        else:
            score += 1.0
            highlights.append("流動性較低 (注意滑價)")

        if score >= 16:
            rating = "🟢 爆量帶勁"
        elif score >= 11:
            rating = "🟢 量價配合"
        else:
            rating = "🟡 量能平淡"

        return MomentumDimensionScore(
            name="📊 量能爆發動能",
            weight=0.20,
            raw_score=score,
            max_score=max_score,
            rating=rating,
            highlights=highlights,
        )

    @staticmethod
    def evaluate_institutional(
        it_streak_days: int,
        it_net_buy_shares: int,
        foreign_streak_days: int,
        foreign_net_buy_shares: int,
        margin_increase_rapid: bool = False,
    ) -> MomentumDimensionScore:
        score = 0.0
        max_score = 25.0
        highlights = []

        # 1. 投信動向 (15 分)
        if it_streak_days >= 5 or (it_streak_days >= 3 and it_net_buy_shares > 2000):
            score += 15.0
            highlights.append(f"投信強烈鎖碼(連{it_streak_days}買, 買超{it_net_buy_shares:,}張)")
        elif it_streak_days >= 3:
            score += 12.0
            highlights.append(f"投信連續買超(連{it_streak_days}買)")
        elif it_net_buy_shares > 500 or it_streak_days >= 1:
            score += 8.0
            highlights.append("投信站在買方")
        elif it_streak_days < 0 and abs(it_streak_days) >= 3:
            score += 0.0
            highlights.append(f"投信連續結帳(連{abs(it_streak_days)}賣)")
        else:
            score += 4.0
            highlights.append("投信中性觀望")

        # 2. 外資與土洋共振 (10 分)
        is_foreign_buying = (foreign_streak_days > 0 or foreign_net_buy_shares > 0)
        is_it_buying = (it_streak_days > 0 or it_net_buy_shares > 0)

        if is_foreign_buying and is_it_buying:
            score += 10.0
            highlights.append("土洋合買共振 (外資+投信齊買)")
        elif is_foreign_buying:
            score += 7.0
            highlights.append(f"外資買超支持 (連{foreign_streak_days}買)")
        elif foreign_streak_days <= -5:
            score += 0.0
            highlights.append(f"外資重度調節 (連{abs(foreign_streak_days)}賣)")
        else:
            score += 4.0
            highlights.append("外資持平")

        if margin_increase_rapid:
            score = max(0.0, score - 3.0)
            highlights.append("⚠️ 融資同增 (散戶籌碼干擾)")

        if score >= 21:
            rating = "🟢 法人重金鎖碼"
        elif score >= 15:
            rating = "🟢 法人偏多買超"
        elif score >= 8:
            rating = "🟡 籌碼多空分歧"
        else:
            rating = "🔴 法人退場調節"

        return MomentumDimensionScore(
            name="🏛️ 法人籌碼動能",
            weight=0.25,
            raw_score=score,
            max_score=max_score,
            rating=rating,
            highlights=highlights,
        )

    @staticmethod
    def evaluate_revenue(
        revenue_yoy_pct: float,
        revenue_mom_pct: float,
        is_all_time_high: bool = False,
    ) -> MomentumDimensionScore:
        score = 0.0
        max_score = 25.0
        highlights = []

        # 1. 營收 YoY (15 分)
        if is_all_time_high or revenue_yoy_pct >= 30.0:
            score += 15.0
            ath_str = "(創歷史新高)" if is_all_time_high else ""
            highlights.append(f"營收爆發 YoY +{revenue_yoy_pct:.1f}% {ath_str}")
        elif revenue_yoy_pct >= 15.0:
            score += 11.0
            highlights.append(f"營收強勁 YoY +{revenue_yoy_pct:.1f}%")
        elif revenue_yoy_pct >= 5.0:
            score += 7.0
            highlights.append(f"營收穩定 YoY +{revenue_yoy_pct:.1f}%")
        elif revenue_yoy_pct >= 0.0:
            score += 4.0
            highlights.append(f"營收持平 YoY +{revenue_yoy_pct:.1f}%")
        else:
            score += 0.0
            highlights.append(f"營收衰退 YoY {revenue_yoy_pct:.1f}%")

        # 2. 營收 MoM (10 分)
        if revenue_mom_pct >= 10.0:
            score += 10.0
            highlights.append(f"月增加速 MoM +{revenue_mom_pct:.1f}%")
        elif revenue_mom_pct > 0.0:
            score += 7.0
            highlights.append(f"月增正向 MoM +{revenue_mom_pct:.1f}%")
        elif revenue_mom_pct >= -5.0:
            score += 4.0
            highlights.append(f"月減平緩 MoM {revenue_mom_pct:.1f}%")
        else:
            score += 1.0
            highlights.append(f"月減顯著 MoM {revenue_mom_pct:.1f}%")

        if score >= 21:
            rating = "🟢 業績高速成長"
        elif score >= 14:
            rating = "🟢 基本面穩健"
        elif score >= 8:
            rating = "🟡 成長平緩"
        else:
            rating = "🔴 營運動能減速"

        return MomentumDimensionScore(
            name="💰 營收成長動能",
            weight=0.25,
            raw_score=score,
            max_score=max_score,
            rating=rating,
            highlights=highlights,
        )

    @classmethod
    def evaluate_stock(
        cls,
        symbol: str,
        name: str,
        current_price: float,
        ma5: float,
        ma20: float,
        ma60: float,
        high_20d: float,
        high_60d: float,
        today_volume: float,
        ma20_volume: float,
        avg_amount_ntd: float,
        it_streak_days: int,
        it_net_buy_shares: int,
        foreign_streak_days: int,
        foreign_net_buy_shares: int,
        revenue_yoy_pct: float,
        revenue_mom_pct: float,
        is_revenue_ath: bool = False,
        is_attention: bool = False,
        is_disposition: bool = False,
        is_suspended: bool = False,
        margin_risk: bool = False,
        analysis_date: Optional[str] = None,
    ) -> MomentumReport:
        if not analysis_date:
            analysis_date = datetime.date.today().strftime("%Y-%m-%d")

        dim_tech = cls.evaluate_technical(current_price, ma5, ma20, ma60, high_20d, high_60d)
        dim_vol = cls.evaluate_volume(today_volume, ma20_volume, avg_amount_ntd)
        dim_inst = cls.evaluate_institutional(it_streak_days, it_net_buy_shares, foreign_streak_days, foreign_net_buy_shares, margin_risk)
        dim_rev = cls.evaluate_revenue(revenue_yoy_pct, revenue_mom_pct, is_revenue_ath)

        total_score = dim_tech.raw_score + dim_vol.raw_score + dim_inst.raw_score + dim_rev.raw_score

        passed_risk = not (is_disposition or is_suspended)
        risk_summary = "正常"
        if is_disposition:
            risk_summary = "處置股票(分盤交易)"
        elif is_suspended:
            risk_summary = "停資停券"
        elif is_attention:
            risk_summary = "注意股票(波動過大)"

        risk_scan = RiskScanResult(
            is_attention=is_attention,
            is_disposition=is_disposition,
            is_suspended=is_suspended,
            margin_ratio_risk=margin_risk,
            risk_summary=risk_summary,
            passed=passed_risk,
        )

        if not passed_risk:
            rating = "🔴 風控一票否決 (禁止進場)"
            action = "⚠️ 列入處置/停資券，流動性受限，強制觀望禁止交易"
        elif total_score >= 90:
            rating = "🟢 極強動能飆股 (Top 5%)"
            action = "🔥 強力買進 / 沿 5MA/10MA 積極順勢抱牢"
        elif total_score >= 75:
            rating = "🟢 強勢動能股 (Top 20%)"
            action = "📈 偏多操作 / 逢回測均線支撐或突破頸線布局"
        elif total_score >= 60:
            rating = "🟡 中度動能股"
            action = "👀 列入自選追蹤 / 等待帶量突破或法人表態"
        else:
            rating = "🔴 動能不足 / 轉弱"
            action = "⏸️ 觀望或減碼 / 避開動能減弱標的"

        entry_price_plan = f"{current_price:.2f} 元附近或回測 5MA({ma5:.2f}元) 不破時分批進場"
        take_profit_plan = f"波段獲利 +15%~+25% ({current_price * 1.18:.2f}元) 開始分批入袋"
        trailing_stop_plan = f"收盤價跌破 10 日均線 ({ma5 * 0.98:.2f}元) 啟動移動停利全數獲利了結"
        stop_loss_plan = f"跌破 20MA ({ma20:.2f}元) 或虧損達 -7% ({current_price * 0.93:.2f}元) 嚴格停損出場"

        return MomentumReport(
            symbol=symbol,
            name=name,
            analysis_date=analysis_date,
            current_price=current_price,
            total_score=total_score,
            rating=rating,
            action_suggestion=action,
            dimensions={
                "tech": dim_tech,
                "volume": dim_vol,
                "institutional": dim_inst,
                "revenue": dim_rev,
            },
            risk_scan=risk_scan,
            entry_price_plan=entry_price_plan,
            take_profit_plan=take_profit_plan,
            trailing_stop_plan=trailing_stop_plan,
            stop_loss_plan=stop_loss_plan,
        )
