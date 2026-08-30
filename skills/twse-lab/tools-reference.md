# TWSEMCPServer 工具參考手冊

本文件整理 TWSEMCPServer 提供的所有 MCP 工具，依資料來源和功能分類。

## TWSE 上市市場工具

### 公司基本資料與治理
- `get_twse_company_info` — 公司基本資料。提供公司的設立資訊、董監事名單、股東會資訊、資本額變動、庫藏股、子公司資訊以及重大訊息。

### 財務報表與基本面
- `get_twse_financial_statements` — 財務報表。查詢季資產負債表、損益表、現金流量表，以及 EPS、ROE、ROA 與各項利潤率指標。
- `get_twse_stock_month_revenue` — 每月營收。查詢個股每月的營業收入變化與歷史紀錄。

### ESG 與永續資料
- `get_twse_esg_info` — ESG 資訊。包含 ESG 評級、溫室氣體排放量（範疇 1/2/3）、能源與水資源消耗、廢棄物管理及員工權益等永續相關資料。

### 每日交易資訊
- `get_twse_stock_day` — 個股日成交資訊（開高低收量）。
- `get_twse_stock_day_all` — 全部股票當日成交資訊。
- `get_twse_stock_day_avg` — 個股月均價。
- `get_twse_stock_week` — 個股週行情。
- `get_twse_stock_month` — 個股月行情。
- `get_twse_mi_index` — 每日市場成交資訊。
- `get_twse_fmtqik` — 加權指數歷史行情。
- `get_twse_fmsrfk` — 各類指數日成交量值。
- `get_twse_industry_day` — 產業別日成交資訊。
- `get_twse_block_trade` — 鉅額交易。
- `get_twse_day_trading_info` — 當日沖銷交易資訊。

### 估值指標
- `get_twse_bwibbu_all` — 全部股票本益比、殖利率、股價淨值比。適合用於選股與基本面估值分析。

### 三大法人與籌碼
- `get_twse_fund_stats` — 三大法人買賣超日報。
- `get_twse_foreign_investors_trading` — 外資買賣超。
- `get_twse_investment_trust_trading` — 投信買賣超。
- `get_twse_dealer_trading` — 自營商買賣超。

### 融資融券
- `get_twse_fund_margin` — 融資融券統計。
- `get_twse_margin_balance` — 融資融券餘額。追蹤散戶動向與市場槓桿。

### 股利與除權息
- `get_twse_dividend_info` — 股利資訊。查詢歷年股利發放與配息紀錄。
- `get_twse_ex_dividend_info` — 除權息資訊。包含除權息參考價及相關日程。

### 注意與處置
- `get_twse_attention_stock` — 注意股票。查詢因交易異常被列為注意的標的。
- `get_twse_disposition_stock` — 處置股票。查詢被處置（分盤交易）的標的。
- `get_twse_suspended_stock` — 停資停券股票。

### 即時報價
- `get_twse_realtime_quote` — 上市個股即時報價。提供盤中即時的委買委賣與成交資訊。

### 其他
- `get_twse_latest_news` — 最新重大訊息。
- `get_twse_market_highlight` — 市場重點摘要。
- `get_twse_warrant_trading` — 權證交易資訊。
- `get_twse_etf_trading` — ETF 交易資訊。
- `get_twse_stock_trend` — 個股趨勢分析。結合多維度資料提供個股的走勢判斷。

## TPEx 上櫃市場工具
- `get_tpex_stock_day` — 櫃買個股日成交。
- `get_tpex_stock_day_all` — 櫃買全部股票當日成交。
- `get_tpex_stock_info` — 櫃買個股資訊。
- `get_tpex_index` — 櫃買指數。
- `get_tpex_fund_stats` — 櫃買三大法人買賣超。
- `get_tpex_margin_balance` — 櫃買融資融券餘額。
- `get_tpex_foreign_investors_trading` — 櫃買外資買賣超。
- `get_tpex_realtime_quote` — 上櫃個股即時報價。

## TAIFEX 期貨與選擇權工具
- `get_taifex_futures_daily` — 期貨每日交易行情。
- `get_taifex_options_daily` — 選擇權每日交易行情。
- `get_taifex_institutional_futures` — 三大法人期貨部位。
- `get_taifex_institutional_options` — 三大法人選擇權部位。
- `get_taifex_put_call_ratio` — Put/Call Ratio。判斷市場多空情緒的重要指標。
- `get_taifex_large_trader_futures` — 大額交易人期貨未沖銷部位。
- `get_taifex_large_trader_options` — 大額交易人選擇權未沖銷部位。
- `get_taifex_futures_history` — 期貨歷史 OHLC（回溯查詢）。
- `get_taifex_institutional_futures_history` — 三大法人期貨歷史部位（回溯查詢）。

## 內建 Prompt 模板

TWSEMCPServer 提供 7 個內建 Prompt 模板，用於引導分析任務：

1. `stock_trend_analysis_prompt` — **個股趨勢分析**
   - **用途**：綜合個股的技術面、基本面與籌碼面資料，判斷未來的可能走勢。適用於單一股票的深入評估。
2. `foreign_investment_analysis_prompt` — **外資投資分析**
   - **用途**：分析外資在特定個股或市場的買賣超動向，找出外資青睞或拋售的標的與趨勢。
3. `market_hotspot_monitoring_prompt` — **市場熱點監控**
   - **用途**：掃描市場資金流向、強勢產業與異常交易量，幫助快速捕捉盤面主流與題材。
4. `taifex_derivatives_prompt` — **期貨選擇權分析**
   - **用途**：解讀期指與選擇權市場（如大額交易人部位、三大法人留倉、P/C Ratio），評估大盤多空與避險情緒。
5. `institutional_flow_prompt` — **法人資金流向分析**
   - **用途**：追蹤三大法人（外資、投信、自營商）在現貨與期貨的綜合動向，判斷機構大戶的整體策略。
6. `company_fundamental_healthcheck_prompt` — **公司財報體檢**
   - **用途**：深入檢視企業的財務報表（EPS、三率、資產負債結構），評估公司的財務健康狀況與長期投資價值。
7. `pre_trade_risk_scan_prompt` — **買前風險掃描**
   - **用途**：在執行交易前，檢查個股是否被列為注意/處置股票、有無重大負面訊息或籌碼面異常，作為風險控管的最後防線。
8. `taiwan_stock_momentum_prompt` — **台股多因子動能分析**
   - **用途**：整合技術面均線多頭、暴增量能突破、投信/外資法人連買、營收創高及買前風控，計算 100 分制動能評分並擬定進出場與嚴格停損計畫。

