# -*- coding: utf-8 -*-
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
    stocks = ["2330", "2317", "2303", "2634"]
    print(f"開始評估股票: {stocks}...")
    
    scorer = ChipRevenueScorer()
    
    # 取得股票名稱對應表
    try:
        info = scorer.api.taiwan_stock_info()
        name_map = dict(zip(info["stock_id"], info["stock_name"]))
    except Exception:
        name_map = {}

    reports = scorer.batch_evaluate(stocks, delay=1.0)

    html_template = """<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>籌碼強度 × 月營收動能 分析報告</title>
    <style>
        :root {{
            --bg-color: #ffffff;
            --text-color: #333333;
            --container-bg: #fdfdfd;
            --table-header: #0288D1;
            --table-row: #ffffff;
            --table-row-alt: #f1f8fc;
            --border-color: #dddddd;
            --btn-bg: #e0e0e0;
            --btn-text: #333;
            --card-bg: #ffffff;
        }}
        [data-theme="dark"] {{
            --bg-color: #121212;
            --text-color: #e0e0e0;
            --container-bg: #1e1e1e;
            --table-header: #01579B;
            --table-row: #242424;
            --table-row-alt: #2c2c2c;
            --border-color: #444444;
            --btn-bg: #444;
            --btn-text: #eee;
            --card-bg: #242424;
        }}
        body {{
            background-color: var(--bg-color);
            color: var(--text-color);
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            font-size: 16px;
            transition: all 0.3s ease;
        }}
        .container {{
            max-width: 1100px;
            margin: 0 auto;
            background-color: var(--container-bg);
            padding: 40px;
            border-radius: 12px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }}
        .controls {{
            position: fixed;
            top: 20px;
            right: 20px;
            display: flex;
            gap: 10px;
            background: var(--container-bg);
            padding: 10px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.2);
            z-index: 1000;
        }}
        button {{
            background-color: var(--btn-bg);
            color: var(--btn-text);
            border: 1px solid var(--border-color);
            padding: 8px 16px;
            border-radius: 6px;
            cursor: pointer;
            font-weight: bold;
            transition: opacity 0.2s;
        }}
        button:hover {{
            opacity: 0.8;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 20px;
        }}
        th, td {{
            border: 1px solid var(--border-color);
            padding: 12px;
            text-align: center;
        }}
        th {{
            background-color: var(--table-header);
            color: white;
            font-weight: 600;
        }}
        tr:nth-child(even) td {{
            background-color: var(--table-row-alt);
        }}
        tr:nth-child(odd) td {{
            background-color: var(--table-row);
        }}
        .section-title {{
            border-bottom: 3px solid var(--table-header);
            padding-bottom: 8px;
            margin-top: 40px;
            margin-bottom: 20px;
        }}
        .footer {{
            text-align: center;
            margin-top: 60px;
            padding-top: 20px;
            border-top: 1px solid var(--border-color);
            font-size: 1.1em;
            font-weight: bold;
            color: #888;
        }}
        .card {{
            background-color: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 25px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.05);
        }}
        .card h3 {{
            margin-top: 0;
            color: var(--table-header);
        }}
        ul li {{
            margin-bottom: 10px;
            line-height: 1.5;
        }}
    </style>
</head>
<body>
    <div class="controls">
        <button onclick="zoomIn()">字體放大 A+</button>
        <button onclick="zoomOut()">字體縮小 A-</button>
        <button onclick="toggleTheme()">切換主題 🌓</button>
    </div>

    <div class="container">
        <h1 style="text-align: center;">🚀 籌碼強度 × 月營收動能 分析報告</h1>
        
        <h2 class="section-title">📊 技能原理說明</h2>
        <p>本策略基於量化回測驗證，結合「法人籌碼認可」與「基本面成長」，並排除單純籌碼好但無基本面支撐的地雷股。</p>
        <ul>
            <li><strong>投信籌碼強度 (25分)</strong>：<code>20日投信淨買超 ÷ 20日成交量</code>。用「占比」取代絕對股數，消除大型股偏誤。</li>
            <li><strong>投信累計買超量 (15分)</strong>：<code>10日累計買超 > 15張</code>。經回測驗證的有效硬門檻，代表投信實質鎖碼。</li>
            <li><strong>月營收 YoY (20分)</strong>：<code>最新月營收年增率</code>。回測顯示 YoY > 20% 為最佳成長門檻。</li>
            <li><strong>營收創 12 月新高 (25分)</strong>：<code>近 3 月均值是否創過去 12 個月最高</code>。確認基本面實質突破。</li>
            <li><strong>外資動向 (15分)</strong>：反直覺因子。當投信買超時，若「外資賣超」反而是未來報酬最佳的組合（勝率 52%）；若外資也買超，代表共識已高，後續上漲空間受限。</li>
        </ul>

        <h2 class="section-title">📁 資料來源</h2>
        <p>所有原始數據皆透過 <strong>FinMind API</strong> 即時取得，以確保資料準確性：</p>
        <ul>
            <li><code>taiwan_stock_institutional_investors</code>: 取得投信與外資每日買賣超數據，計算籌碼強度與外資動向。</li>
            <li><code>taiwan_stock_daily</code>: 取得每日成交量，計算籌碼集中度與流動性 (300張門檻)。</li>
            <li><code>taiwan_stock_month_revenue</code>: 取得歷史月營收，計算 YoY 與是否創新高。</li>
        </ul>

        <h2 class="section-title">🏆 綜合排行榜</h2>
        <table>
            <thead>
                <tr>
                    <th>排名</th>
                    <th>代號</th>
                    <th>總分</th>
                    <th>籌碼強度</th>
                    <th>累計量</th>
                    <th>營收 YoY</th>
                    <th>營收創高</th>
                    <th>外資</th>
                    <th>評級</th>
                </tr>
            </thead>
            <tbody>
                {ranking_rows}
            </tbody>
        </table>

        <h2 class="section-title">📝 個股詳細報告</h2>
        {detail_cards}

        <div class="footer">
            Made with ❤️ by 乙仔
        </div>
    </div>

    <script>
        let currentSize = 16;
        function zoomIn() {{
            currentSize += 2;
            document.body.style.fontSize = currentSize + 'px';
        }}
        function zoomOut() {{
            currentSize = Math.max(10, currentSize - 2);
            document.body.style.fontSize = currentSize + 'px';
        }}
        function toggleTheme() {{
            const body = document.body;
            if (body.getAttribute('data-theme') === 'dark') {{
                body.removeAttribute('data-theme');
            }} else {{
                body.setAttribute('data-theme', 'dark');
            }}
        }}
    </script>
</body>
</html>"""

    ranking_rows = ""
    for idx, r in enumerate(reports, 1):
        chip = r.factors.get("ChipIntensity")
        accum = r.factors.get("TrustAccum")
        yoy = r.factors.get("RevenueYoY")
        high = r.factors.get("RevenueHigh")
        foreign = r.factors.get("ForeignFlow")

        chip_s = f"{chip.score:.0f}/25" if chip else "—"
        accum_s = f"{accum.score:.0f}/15" if accum else "—"
        yoy_s = f"{yoy.score:.0f}/20" if yoy else "—"
        high_s = f"{high.score:.0f}/25" if high else "—"
        foreign_s = f"{foreign.score:.0f}/15" if foreign else "—"
        warn = " ⚠️" if r.liquidity_warning else ""

        ranking_rows += f'''
                <tr>
                    <td>{idx}</td>
                    <td><strong>{r.stock_id} {name_map.get(r.stock_id, "")}</strong>{warn}</td>
                    <td><strong>{r.total_score:.0f}</strong></td>
                    <td>{chip_s}</td>
                    <td>{accum_s}</td>
                    <td>{yoy_s}</td>
                    <td>{high_s}</td>
                    <td>{foreign_s}</td>
                    <td>{r.rating_emoji} {r.rating}</td>
                </tr>'''

    detail_cards = ""
    for r in reports:
        factors_html = ""
        for name, f in r.factors.items():
            factors_html += f'''
                <tr>
                    <td><strong>{f.name}</strong></td>
                    <td>{f.score:.0f}/{f.max_score:.0f}</td>
                    <td>{f.raw_label}</td>
                    <td>{f.reason}</td>
                </tr>'''

        detail_cards += f'''
        <div class="card">
            <h3>{r.rating_emoji} {r.stock_id} {name_map.get(r.stock_id, "")} - {r.rating} (總分: {r.total_score:.0f})</h3>
            <p><strong>分析日期:</strong> {r.analysis_date}</p>
            {f'<p style="color: #d32f2f;"><strong>⚠️ {r.liquidity_warning}</strong></p>' if r.liquidity_warning else ''}
            <table>
                <thead>
                    <tr>
                        <th>評估因子</th>
                        <th>得分</th>
                        <th>原始數值</th>
                        <th>說明</th>
                    </tr>
                </thead>
                <tbody>
                    {factors_html}
                </tbody>
            </table>
        </div>'''

    final_html = html_template.format(
        ranking_rows=ranking_rows,
        detail_cards=detail_cards
    )

    output_path = os.path.join(project_root, "chip_revenue_report.html")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(final_html)
        
    print(f"\\n✅ HTML 報告已成功生成：{output_path}")

if __name__ == "__main__":
    main()
