<div align="center">

# 乙仔台股研究室（Yizai-TWSE-Lab）📊🔬

**讓 AI 幫你分析台股🤖📈**

乙仔台股研究室（Yizai-TWSE-Lab）是基於 [TWSEMCPServer](https://github.com/twjackysu/TWSEMCPServer) 的台灣股市 AI 投資研究助手技能包。
透過 160+ 個 MCP 工具，AI 可以即時查詢台灣證交所（TWSE）、櫃買中心（TPEx）、期交所（TAIFEX）的公開資料，
為你提供個股分析、市場趨勢、法人動向、財報體檢、風險掃描等全方位投資研究。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![MCP](https://img.shields.io/badge/MCP-Compatible-green.svg)](https://modelcontextprotocol.io/)
[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![TWSEMCPServer](https://img.shields.io/badge/TWSEMCPServer-twjackysu-blue.svg)](https://github.com/twjackysu/TWSEMCPServer)
[![FinMind](https://img.shields.io/badge/Data-FinMind-orange.svg)](https://github.com/FinMind/FinMind)

</div>

## 📖 目錄

- [什麼是乙仔台股研究室（Yizai-TWSE-Lab）？](#什麼是-yizai-twse-lab)
- [安裝](#安裝)
- [✨ 分析情境](#-分析情境)
- [🧮 進階功能](#-進階功能)
- [🛠️ 技術棧](#️-技術棧)
- [📦 工具總覽](#-工具總覽)
- [📚 文件說明](#-文件說明)
- [💡 靈感來源](#-靈感來源)
- [⚠️ 免責聲明](#️-免責聲明)

## 什麼是乙仔台股研究室（Yizai-TWSE-Lab）？

這是一套 **AI 投資研究技能包**（Agent Skill），讓 AI 編碼助手（如 Claude Desktop、VSCode Copilot、Cursor、Gemini CLI）學會如何運用 TWSEMCPServer 的 160+ 個 MCP 工具，進行台灣股市的專業投資研究。

**你不需要寫任何程式碼** — 只需用自然語言提問，AI 就會自動呼叫對應的 MCP 工具，取得即時數據並產生結構化分析報告。

### 與 FinLab AI 的差異

| 項目 | [FinLab AI](https://github.com/koreal6803/finlab-ai) | Yizai-TWSE-Lab |
|------|----------|----------------|
| 核心定位 | 量化策略回測框架 | 台股投資研究助手 |
| 資料來源 | FinLab 平台 API（需 Token） | TWSEMCPServer（免費開源） |
| 使用方式 | 需撰寫 Python 程式碼 | 自然語言對話，免寫程式 |
| 工具數量 | 6 個 MCP 工具 | **160+ 個 MCP 工具** |
| 涵蓋範圍 | 多國市場（TW/US/KR/JP/HK） | 台灣市場（TWSE + TPEx + TAIFEX） |
| 安裝門檻 | 需安裝 uv + FinLab + API Token | 只需設定 MCP Server |

## 安裝

### 方式一：uvx（推薦）

在你的 AI 工具設定中加入 MCP Server：

```json
{
  "mcpServers": {
    "twstockmcpserver": {
      "command": "uvx",
      "args": ["twstockmcpserver@latest"]
    }
  }
}
```

### 方式二：Docker

```json
{
  "mcpServers": {
    "twstockmcpserver": {
      "command": "docker",
      "args": [
        "run", "-i", "--rm", "--pull=always",
        "-e", "MCP_STDIO=1",
        "ghcr.io/twjackysu/twsemcpserver:latest"
      ]
    }
  }
}
```

### 方式三：Streamable HTTP（免安裝）

```json
{
  "mcpServers": {
    "twstockmcpserver": {
      "transport": "streamable_http",
      "url": "https://TW-Stock-MCP-Server.fastmcp.app/mcp"
    }
  }
}
```

> 💡 以上設定依你使用的 AI 工具而異：
> - **Claude Desktop**：`claude_desktop_config.json`
> - **VSCode Copilot / Cursor**：IDE 的 MCP 設定
> - **Gemini CLI**：`~/.gemini/settings.json`
> - **Cline**：`cline_mcp_settings.json`

## ✨ 分析情境

### 📊 個股趨勢研判
短中長期技術面、基本面、籌碼面綜合分析

> *"分析台積電(2330)最近的走勢"*
> *"鴻海(2317)適合長期投資嗎？"*

### 💰 外資投資解讀
外資持股、產業流向、個股進出追蹤

> *"外資最近在買什麼股票？"*
> *"半導體業外資投資趨勢如何？"*

### 🔥 市場熱點捕捉
重大訊息、異常成交、權證活躍度監控

> *"今天有什麼重大消息？"*
> *"哪些股票交易量異常活躍？"*

### 💎 股利投資規劃
高殖利率篩選、除權息行事曆、配息穩定性分析

> *"推薦一些高殖利率股票"*
> *"下個月有哪些公司要除權息？"*

### 🎯 投資標的篩選
價值股/成長股篩選、ESG 風險評估

> *"幫我找一些被低估的價值股"*
> *"ESG 表現好的公司有哪些？"*

### ⚡ 台股多因子動能策略（新功能）
四維共振（均線多頭 + 爆量突破 + 投信鎖碼 + 營收創高）100 分制評分與嚴格停損停利風控

> *"幫我分析台積電(2330)與廣達(2382)的動能分數與進場時機"*
> *"篩選目前台股投信連買且營收創高的強勢動能飆股"*

## 🧮 進階功能

### 期貨籌碼與選擇權分析
Put/Call Ratio、大額交易人未沖銷部位、三大法人期貨/選擇權部位

> *"台指期籌碼現在偏多還是偏空？"*
> *"選擇權大額交易人在哪個價位布局？"*

### 三大法人籌碼流向
上市/上櫃三大法人買賣超、外資產業配置

> *"三大法人今天買超哪些股票？"*
> *"外資在哪個產業加碼？"*

### 個股財報體檢
獲利能力、成長性、財務結構、配息政策、公司治理五面向分析

> *"幫我做台積電的財報體檢"*
> *"這家公司的財務體質健不健康？"*

### 買前風險掃描
處置股、注意股、當沖限制、停資停券名單比對

> *"這檔股票買進前有沒有被列處置或注意？"*
> *"最近有哪些股票被停資停券？"*

### 期貨/三大法人歷史回溯查詢
TAIFEX OpenAPI 僅提供最新一個交易日，TWSEMCPServer 額外串接期交所網站，可回溯查詢歷史資料

> *"幫我拉台指期最近一個月的每日 OHLC"*
> *"外資期貨部位最近一個月的變化趨勢？"*

## 🛠️ 技術棧

### 架構總覽

```mermaid
flowchart TB
    subgraph USER["👤 使用者"]
        Q["自然語言提問"]
    end
    subgraph AI["🤖 AI 助手層（Claude / Cursor / Gemini CLI...）"]
        SK["Agent Skill 技能包<br/>SKILL.md + 5 份知識文件"]
    end
    subgraph MCP["🔌 MCP 工具層 — TWSEMCPServer"]
        T["160+ MCP 工具<br/>8 個 Prompt 模板"]
    end
    subgraph PY["🐍 Python 量化模型層"]
        MOM["momentum_strategy.py<br/>四維共振動能模型"]
        BUF["buffett_value_scorer.py<br/>巴菲特六指標評分"]
        CHIP["chip_revenue_scorer.py<br/>籌碼×營收五因子"]
    end
    subgraph DATA["📡 資料來源層"]
        TWSE["TWSE OpenAPI / Web API<br/>上市資料"]
        TPEX["TPEx 櫃買中心<br/>上櫃資料"]
        TAIFEX["TAIFEX 期交所<br/>期貨選擇權"]
        FM["FinMind API<br/>50+ 資料集"]
    end
    Q --> SK
    SK --> T
    T --> TWSE & TPEX & TAIFEX
    PY --> FM
    SK --> MD["📊 Markdown 分析報告"]
    PY --> HTML["📊 HTML 圖表報告"]
```

### 分層說明

| 層級 | 技術 | 說明 |
|------|------|------|
| 🤖 AI 助手層 | Claude Desktop / Claude Code / Cursor / VSCode Copilot / Gemini CLI / Cline | 任何支援 MCP 協議的 AI 客戶端皆可使用 |
| 📖 Agent Skill 層 | Anthropic Agent Skills 規格（`SKILL.md`） | 3 個技能（`twse-lab`、`buffett-value`、`chip-revenue`），以 Markdown 文件教會 AI 台股分析方法論 |
| 🔌 MCP 工具層 | [TWSEMCPServer](https://github.com/twjackysu/TWSEMCPServer)（FastMCP） | 160+ 個 MCP 工具（命名前綴 `get_twse_*` / `get_tpex_*` / `get_taifex_*`），支援 stdio（uvx）、Docker、Streamable HTTP 三種接入方式 |
| 🐍 量化模型層 | Python 3.10+ / pandas / dataclasses | 3 套自製評分模型：四維共振動能、巴菲特價值、籌碼×營收動能 |
| 📡 資料來源層 | TWSE / TPEx / TAIFEX 官方公開 API、FinMind API | 全部來自官方公開資訊，每日更新 |
| 📊 輸出層 | Markdown / HTML | 結構化分析報告與視覺化 HTML 報表（`examples/generate_html_report.py`） |

### Python 量化模型

| 模型 | 檔案 | 評分機制 | 資料來源 |
|------|------|---------|---------|
| 🚀 四維共振動能模型 | `src/momentum_strategy.py` | 技術價格 + 爆量突破 + 法人籌碼 + 營收成長，100 分制，含買前風控一票否決與停損停利計畫 | TWSEMCPServer |
| 💎 巴菲特價值評分 | `src/buffett_value_scorer.py` | EPS 成長 / 自由現金流 / ROIC / 負債比 / 淨利率 / 連年配息，6 指標滿分 6 分 | FinMind API（近 10 年財報） |
| 💹 籌碼×營收動能評分 | `src/chip_revenue_scorer.py` | 投信籌碼強度 / 累計買超 / 營收 YoY / 營收創 12 月新高 / 外資動向，五因子 100 分制 | FinMind API |

### Python 依賴套件

| 套件 | 版本 | 用途 |
|------|------|------|
| [pandas](https://pandas.pydata.org/) | ≥ 2.0 | 財務數據處理與指標計算 |
| [FinMind](https://github.com/FinMind/FinMind) | ≥ 2.0 | 台股開源資料 SDK（評分模型的資料來源） |
| requests | ≥ 2.28 | HTTP API 請求 |
| tabulate | ≥ 0.9 | 表格格式化輸出 |
| python-dotenv | ≥ 1.0 | 環境變數管理 |

### Python 模組快速體驗

不透過 AI 對話，也可以直接用 Python 執行評分模型：

```bash
pip install -r requirements.txt

# 台股多因子動能掃描
python examples/run_momentum_scanner.py

# 巴菲特價值投資掃描
python examples/buffett_scan.py

# 籌碼×營收動能掃描
python examples/chip_revenue_scan.py
```

> 💡 至 [FinMind 官網](https://finmindtrade.com/)免費註冊後，將 Token 設定在環境變數 `FINMIND_API_TOKEN`，API 請求上限可由 300/hr 提高至 600/hr。

### 📄 範例報告

`examples/` 內附有實際產出的 HTML 報告，可點開預覽輸出格式：

| 範例報告 | 說明 |
|---------|------|
| [report_2330_buffett.html](examples/report_2330_buffett.html) | 台積電(2330) 巴菲特價值投資評分報告 |
| [chip_revenue_report.html](examples/chip_revenue_report.html) | 籌碼強度 × 月營收動能分析報告 |
| [2634_report.html](examples/2634_report.html) | 漢翔(2634) 綜合分析報告（動能 + 巴菲特 + 籌碼） |
| [report_2634.html](examples/report_2634.html) | 漢翔(2634) 投資分析報告（法人籌碼 + 買前風險掃描） |

> ⚠️ 範例報告僅供輸出格式預覽，資料為歷史快照，不構成投資建議。

## 📦 工具總覽

TWSEMCPServer 提供 **160+ 個 MCP 工具**，涵蓋台灣股市完整的投資研究需求：

| 類別 | 工具數量 | 涵蓋內容 |
|------|---------|---------|
| TWSE OpenAPI | ~143 個 | 公司資料、董監事、財報、ESG、ETF、權證 |
| TWSE Web API | ~16 個 | 即時報價、歷史 K 線、本益比、融資融券、三大法人 |
| TPEx（上櫃） | ~7 個 | 櫃買個股、法人、融資融券、指數 |
| TAIFEX（期貨） | ~8 個 | 期貨/選擇權報價、法人部位、大額交易人、P/C Ratio |

### 內建 Prompt 模板

TWSEMCPServer 還提供 **8 個預建分析模板**，一鍵觸發多工具組合分析：

| Prompt 模板 | 用途 |
|------------|------|
| `stock_trend_analysis_prompt` | 個股趨勢分析（技術面 + 基本面 + 籌碼面） |
| `foreign_investment_analysis_prompt` | 外資投資解讀與產業流向 |
| `market_hotspot_monitoring_prompt` | 市場熱點與異常交易監控 |
| `taifex_derivatives_prompt` | 期貨選擇權籌碼分析 |
| `institutional_flow_prompt` | 法人資金流向追蹤 |
| `company_fundamental_healthcheck_prompt` | 公司財報五面向體檢 |
| `pre_trade_risk_scan_prompt` | 買前風險掃描（處置/注意/停資停券） |
| `taiwan_stock_momentum_prompt` | 台股多因子動能選股與強勢股評分（技術+量能+籌碼+營收） |

## 📚 文件說明

| 文件 | 內容 |
|------|------|
| [SKILL.md](skills/twse-lab/SKILL.md) | 核心技能定義、AI 身份與工作流程 |
| [tools-reference.md](skills/twse-lab/tools-reference.md) | 160+ MCP 工具完整參考手冊 |
| [analysis-scenarios.md](skills/twse-lab/analysis-scenarios.md) | 8 大投資分析情境 + 因子判讀 + 多因子策略 |
| [best-practices.md](skills/twse-lab/best-practices.md) | 查詢規範、財報時程、交易成本、選股原則 |
| [stock-analysis-knowledge.md](skills/twse-lab/stock-analysis-knowledge.md) | 因子投資、技術分析、台股特有知識、風險管理 |

## 💡 靈感來源

本專案站在三個優秀開源專案的肩膀上，向以下作者致謝：

### 1. [TWSEMCPServer](https://github.com/twjackysu/TWSEMCPServer) — 核心引擎 🏗️

台灣股市 MCP Server，基於 FastMCP 打造，將 TWSE OpenAPI、TWSE Web API、櫃買中心（TPEx）、期交所（TAIFEX）的官方公開資料封裝成 **160+ 個 MCP 工具**與 8 個分析模板，支援 PyPI（uvx）、Docker、Streamable HTTP 三種接入方式。

> **本專案的貢獻**：直接以 TWSEMCPServer 作為資料工具層，所有個股報價、法人籌碼、期貨選擇權查詢都由它完成；本專案則補上了 AI 投資研究的**方法論知識文件**與**量化評分模型**。

### 2. [FinLab AI](https://github.com/koreal6803/finlab-ai) — 架構靈感 💡

FinLab 官方 AI 產品（"Let AI discover your next alpha"），以 **Agent Skill（SKILL.md）+ MCP Server** 的架構，讓 AI 自動撰寫量化策略、回測並篩選 Alpha 因子，內建 900+ 欄位資料目錄與 60+ 個完整策略範例。

> **本專案的貢獻**：技能包結構（`skills/` 目錄 + `server.json` 註冊）即是參考此模式，將投資研究方法論寫成 AI 可讀的技能文件，讓 AI 知道「何時呼叫哪個工具、如何判讀數據」。

### 3. [FinMind](https://github.com/FinMind/FinMind) — 資料後盾 📊

台灣最大的金融開源資料庫（Apache-2.0 授權），提供 **50+ 個資料集**（技術面、基本面、籌碼面、衍生性商品、國際市場），資料每日更新，免費 API 即可使用。

> **本專案的貢獻**：Python 量化評分模組（巴菲特價值評分、籌碼×營收動能評分）使用 FinMind SDK 取得**近 10 年財務數據**，進行跨年度的 EPS、ROIC、自由現金流、投信買超等指標計算。

## 🙏 其他致謝

- [台灣證券交易所](https://www.twse.com.tw/)、[櫃買中心](https://www.tpex.org.tw/)、[期交所](https://www.taifex.com.tw/) — 官方公開資料來源

## ⚠️ 免責聲明

本專案提供的所有資訊僅供參考，不構成投資建議。投資有風險，決策前請審慎評估自身風險承受能力，並諮詢專業財務顧問。所有數據來自 TWSE/TPEx/TAIFEX 官方公開資訊與 FinMind 開源資料庫，不保證即時性與完整性。

## 📄 授權

本專案採用 [MIT License](LICENSE) 授權發佈 — 歡迎自由使用、修改與分享。

---

<div align="center">

**Made with ❤️ by 乙仔** · [𝕏 @Yizai_Wu](https://x.com/Yizai_Wu)

乙仔台股研究室（Yizai-TWSE-Lab）— 讓 AI 幫你分析台股 🇹🇼

有任何問題或回饋，歡迎透過 X 私訊或追蹤我！

</div>
