---
name: buffett-value
description: 巴菲特價值投資指標評分。使用 FinMind API 查詢近 10 年 EPS、Free Cash Flow、ROIC、負債比、Net Margin、股息等 6 項指標，對個股進行價值投資評分（滿分 6 分）。適用於個股價值評估、長期投資篩選等場景。
---

# 巴菲特價值投資指標 (Buffett Value Investment Indicators)

## 概述

本 Skill 提供基於巴菲特價值投資理念的個股評分系統。使用 FinMind API 查詢近 10 年的六大財務指標，依據嚴格的量化標準進行評分，幫助篩選具有長期投資價值的優質股票。

## 觸發條件

當使用者提出以下類型的需求時，啟用此 Skill：
- 「幫我用巴菲特指標分析 XXX」
- 「這支股票符不符合價值投資？」
- 「幫我做價值投資評分」
- 「XXX 的 EPS、現金流、ROIC 表現如何？」
- 「哪些股票適合長期投資？」

## 評分規則（滿分 6 分）

| # | 指標 | 滿分 | 得分條件 |
|---|------|:----:|----------|
| 1 | **EPS 穩定成長** | 1 分 | 近 10 年穩定或持續成長（下降年數 ≤ 2 年且整體向上） |
| 2 | **自由現金流 (FCF)** | 1 分 | 近 10 年 FCF 皆為正數 |
| 3 | **ROIC (資本回報率)** | 1 分 | 近 10 年 ROIC 皆 > 10% |
| 4 | **負債比** | 1 分 | 最近 1 年負債比 < 50% |
| 5 | **淨利率 (Net Margin)** | 1 分 | 平均 > 20% 得 1 分；> 10% 或近年持續成長得 0.5 分 |
| 6 | **連續配息** | 1 分 | 近 10 年每年都有配發現金股利 |

### 評級標準

| 總分 | 評級 | 說明 |
|:----:|:----:|------|
| ≥ 5.0 | A | 優質價值股 |
| ≥ 4.0 | B | 良好 |
| ≥ 3.0 | C | 普通 |
| < 3.0 | D | 不符合價值投資標準 |

## 使用方式

### Python 程式碼

```python
from dotenv import load_dotenv
from src.buffett_value_scorer import BuffettValueScorer

load_dotenv()
scorer = BuffettValueScorer()
report = scorer.evaluate("2330")
print(report.to_markdown())
```

### 命令列

```bash
# 單支股票
.venv\Scripts\python.exe examples\buffett_scan.py 2330

# 多支股票比較
.venv\Scripts\python.exe examples\buffett_scan.py 2330 2317 2454
```

## 資料來源

所有資料透過 FinMind API 取得，對應的 Dataset 如下：

| 指標 | FinMind 方法 | 會計科目 |
|------|-------------|---------|
| EPS | `taiwan_stock_financial_statement` | `type == "EPS"` |
| FCF | `taiwan_stock_cash_flows_statement` | `CashFlowsFromOperatingActivities` + `CashProvidedByInvestingActivities` |
| ROIC | 損益表 + 資產負債表 | `OperatingIncome`、`TAX`、`Equity`、`LongtermBorrowings`、`CashAndCashEquivalents` |
| 負債比 | `taiwan_stock_balance_sheet` | `Liabilities` / `TotalAssets` |
| Net Margin | `taiwan_stock_financial_statement` | `IncomeAfterTaxes` / `Revenue` |
| 股息 | `taiwan_stock_dividend` | `CashEarningsDistribution` |

## 注意事項

1. **EPS 累計值注意**：FinMind 的 EPS 為單季原始值。若發生無償配股，歷史 EPS 可能被追溯調整但 FinMind 不會回改，跨季合計時建議改用 `IncomeAfterTaxes`。本模組取各年度最後一季的累計值。
2. **資產負債表範圍**：FinMind 的資產負債表資料從 2011 年起，近 10 年（2016~2025）在範圍內。
3. **API 限流**：免費方案有請求次數限制，掃描多檔時請注意間隔。
4. **免責聲明**：本評分僅供投資研究參考，不構成投資建議。

## 核心檔案

- [`src/buffett_value_scorer.py`](file:///d:/03-AI/Yizai-TWSE-Lab/src/buffett_value_scorer.py) — 核心評分模組
- [`examples/buffett_scan.py`](file:///d:/03-AI/Yizai-TWSE-Lab/examples/buffett_scan.py) — 範例腳本
