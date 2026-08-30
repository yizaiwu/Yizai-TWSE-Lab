"""
FinMind 台股資料範例（使用 API Token 認證）
參考文章：https://finlab.finance/blog/python-get-taiwan-stock-data

使用方式：
    .venv\\Scripts\\python.exe examples\\finmind_demo.py
"""

import os
from dotenv import load_dotenv
from FinMind.data import DataLoader

# 從 .env 載入環境變數
load_dotenv()

# 建立 DataLoader 並用 token 登入（提高 API 額度）
api = DataLoader()
token = os.getenv("FINMIND_API_TOKEN")
if token:
    api.login_by_token(api_token=token)
    print("[OK] 已使用 API Token 登入 FinMind")
else:
    print("[WARN] 未找到 FINMIND_API_TOKEN，使用免費額度（請求次數較低）")

# 抓取台積電 (2330) 近期日收盤資料
print()
print("=" * 60)
print("[範例] 台積電 (2330) 日成交資料")
print("=" * 60)

df = api.taiwan_stock_daily(stock_id="2330", start_date="2024-01-01")
print(df.tail(10))

print()
print(f"共取得 {len(df)} 筆資料")
print(f"資料期間：{df['date'].iloc[0]} ~ {df['date'].iloc[-1]}")
print(f"欄位：{list(df.columns)}")
