import os
import sys
from datetime import datetime
from dotenv import load_dotenv

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.buffett_value_scorer import BuffettValueScorer

# HTML Template (Adapted from twse-lab html-template.html)
HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{stock_id}} - 巴菲特價值投資指標分析</title>
<style>
:root {
  --bg-color: #f4f6fa;
  --text-color: #2c3e50;
  --card-bg: #fff;
  --card-shadow: 0 1px 4px rgba(0,0,0,.06);
  --header-bg: linear-gradient(135deg,#1a2a4a,#2c5aa0);
  --th-bg: #eef2f8;
  --td-border: #eef0f4;
  --tr-hover: #f8fafd;
  --warn-bg: #fff7e6;
  --warn-border: #f0a020;
  --label-color: #7f8c8d;
  --note-color: #95a5a6;
  --up-color: #d64541;
  --down-color: #26a65b;
  --base-font-size: 16px;
}
body.dark-mode {
  --bg-color: #121212;
  --text-color: #e0e0e0;
  --card-bg: #1e1e1e;
  --card-shadow: 0 1px 4px rgba(0,0,0,.5);
  --header-bg: linear-gradient(135deg,#0f192d,#1a365d);
  --th-bg: #2a2a2a;
  --td-border: #333;
  --tr-hover: #252525;
  --warn-bg: #332a10;
  --warn-border: #d48806;
  --label-color: #aaa;
  --note-color: #888;
  --up-color: #ff6b6b;
  --down-color: #4cd137;
}
* { margin:0; padding:0; box-sizing:border-box; }
html { font-size: var(--base-font-size); }
body { font-family:"Microsoft JhengHei","PingFang TC","Segoe UI",sans-serif; background:var(--bg-color); color:var(--text-color); line-height:1.65; transition: background 0.3s, color 0.3s; }
.wrap { max-width:980px; margin:0 auto; padding:24px 16px 60px; position:relative; }
header { background:var(--header-bg); color:#fff; border-radius:14px; padding:28px 30px; margin-bottom:20px; position:relative; }
header h1 { font-size:1.5rem; margin-bottom:6px; padding-right:120px; }
header .sub { color:#cfe0ff; font-size:0.875rem; }
.kpis { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:12px; margin-bottom:20px; }
.kpi { background:var(--card-bg); border-radius:12px; padding:16px 18px; box-shadow:var(--card-shadow); transition: background 0.3s; }
.kpi .label { font-size:0.75rem; color:var(--label-color); }
.kpi .value { font-size:1.5rem; font-weight:700; margin-top:2px; }
.kpi .note { font-size:0.6875rem; color:var(--note-color); }
.pass { color:var(--down-color) !important; }
.fail { color:var(--up-color) !important; }
.card { background:var(--card-bg); border-radius:12px; padding:22px 24px; margin-bottom:18px; box-shadow:var(--card-shadow); transition: background 0.3s; }
.card h2 { font-size:1.125rem; margin-bottom:14px; color:var(--text-color); border-left:4px solid #2c5aa0; padding-left:10px; }
table { width:100%; border-collapse:collapse; font-size:0.8125rem; }
th { background:var(--th-bg); color:var(--text-color); text-align:left; padding:8px 10px; font-weight:600; }
td { padding:7px 10px; border-bottom:1px solid var(--td-border); }
tr:hover td { background:var(--tr-hover); }
.grid2 { display:grid; grid-template-columns:1fr 1fr; gap:18px; }
@media (max-width:720px) { .grid2 { grid-template-columns:1fr; } }
.warn { background:var(--warn-bg); border-left:4px solid var(--warn-border); padding:12px 16px; border-radius:8px; font-size:0.8125rem; margin-top:12px; color:var(--text-color); }
.foot { color:var(--note-color); font-size:0.75rem; text-align:center; margin-top:24px; line-height:2; }
.toolbar { position:absolute; top:28px; right:30px; display:flex; gap:6px; }
.toolbar button { background:rgba(255,255,255,0.2); border:1px solid rgba(255,255,255,0.4); color:#fff; border-radius:6px; padding:4px 8px; cursor:pointer; font-size:0.875rem; transition: background 0.2s; }
.toolbar button:hover { background:rgba(255,255,255,0.3); }
@media (max-width:480px) { .toolbar { top:16px; right:16px; } header h1 { padding-right:0; margin-top:30px; } }
</style>
</head>
<body>
<div class="wrap">

<header>
  <div class="toolbar">
    <button onclick="changeFontSize(-1)" title="縮小字體">A-</button>
    <button onclick="changeFontSize(1)" title="放大字體">A+</button>
    <button onclick="toggleTheme()" title="切換深淺色主題">🌓</button>
  </div>
  <h1>📈 {{stock_id}} — 巴菲特價值投資指標分析</h1>
  <div class="sub">資料來源: FinMind (finmindtrade.com) · 生成日期 {{date}}</div>
</header>

<div class="kpis">
  <div class="kpi"><div class="label">綜合評分</div><div class="value">{{total_score}} / {{max_score}}</div><div class="note">滿分 6 分</div></div>
  <div class="kpi"><div class="label">評級</div><div class="value {{rating_color}}">{{rating}}</div><div class="note">A~D 級</div></div>
</div>

<div class="card">
  <h2>指標評分結果</h2>
  <table>
    <tr><th>#</th><th>指標</th><th>得分</th><th>狀態</th><th>詳細說明</th></tr>
    {{indicator_rows}}
  </table>
</div>

<div class="grid2">
{{indicator_tables}}
</div>

<div class="foot">
  {{data_note}}<br>
  本報告由 Yizai-TWSE-Lab (AI) 自動產生，僅供投資研究參考，不構成任何買賣建議。投資有風險，請自負盈虧。<br>
  Made with ❤️ by 乙仔
</div>
</div>

<script>
  function toggleTheme() {
    document.body.classList.toggle('dark-mode');
    const isDark = document.body.classList.contains('dark-mode');
    localStorage.setItem('theme', isDark ? 'dark' : 'light');
  }
  let currentFontSize = 16;
  function changeFontSize(delta) {
    currentFontSize += delta;
    if (currentFontSize < 12) currentFontSize = 12;
    if (currentFontSize > 24) currentFontSize = 24;
    document.documentElement.style.setProperty('--base-font-size', currentFontSize + 'px');
    localStorage.setItem('fontSize', currentFontSize);
  }
  window.onload = function() {
    if (localStorage.getItem('theme') === 'dark') {
      document.body.classList.add('dark-mode');
    }
    const savedSize = localStorage.getItem('fontSize');
    if (savedSize) {
      currentFontSize = parseInt(savedSize);
      document.documentElement.style.setProperty('--base-font-size', currentFontSize + 'px');
    }
  }
</script>
</body>
</html>
"""

def generate_html(stock_id="2330"):
    load_dotenv()
    scorer = BuffettValueScorer()
    report = scorer.evaluate(stock_id)

    # Fetch stock name
    try:
        from FinMind.data import DataLoader
        api = DataLoader()
        info_df = api.taiwan_stock_info()
        stock_name = ""
        if info_df is not None and not info_df.empty:
            match = info_df[info_df["stock_id"] == stock_id]
            if not match.empty:
                stock_name = match["stock_name"].values[0]
    except Exception:
        stock_name = ""

    # Prepare data for HTML
    html = HTML_TEMPLATE
    html = html.replace("{{stock_id}}", f"{report.stock_id} {stock_name}".strip())
    html = html.replace("{{date}}", report.analysis_date)
    html = html.replace("{{total_score}}", f"{report.total_score:.1f}")
    html = html.replace("{{max_score}}", f"{report.max_score:.1f}")
    
    rating_color = "pass" if report.total_score >= 4.0 else "fail"
    html = html.replace("{{rating_color}}", rating_color)
    html = html.replace("{{rating}}", report.rating)

    # Indicator Rows
    order = ["EPS", "FCF", "ROIC", "DebtRatio", "NetMargin", "Dividend"]
    indicator_rows = ""
    indicator_tables = ""
    for idx, key in enumerate(order, 1):
        ind = report.indicators.get(key)
        if not ind:
            continue
        status_color = "pass" if ind.passed else "fail"
        status_icon = "✅" if ind.passed else "❌"
        indicator_rows += f"<tr><td>{idx}</td><td>{ind.name}</td><td>{ind.score:.1f} / {ind.max_score:.1f}</td><td class='{status_color}'>{status_icon}</td><td>{ind.reason}</td></tr>\n"
        
        # Details Table
        if ind.yearly_values:
            table_html = f"<div class='card'><h2>{ind.name} 年度數值</h2><table><tr><th>年度</th><th>數值</th></tr>"
            for year in sorted(ind.yearly_values.keys()):
                val = ind.yearly_values[year]
                if key in ("ROIC", "NetMargin", "DebtRatio"):
                    val_str = f"{val:.2%}"
                elif key == "FCF":
                    val_str = f"{val:,.0f}"
                else:
                    val_str = f"{val:.2f}"
                table_html += f"<tr><td>{year}</td><td>{val_str}</td></tr>"
            table_html += "</table></div>\n"
            indicator_tables += table_html

    html = html.replace("{{indicator_rows}}", indicator_rows)
    html = html.replace("{{indicator_tables}}", indicator_tables)
    html = html.replace("{{data_note}}", report.data_note)

    out_file = os.path.join(project_root, f"report_{stock_id}_buffett.html")
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"\\nHTML report generated: {out_file}")

if __name__ == "__main__":
    generate_html(sys.argv[1] if len(sys.argv) > 1 else "2330")
