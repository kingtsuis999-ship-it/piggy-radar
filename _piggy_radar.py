import requests
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime
import pytz
import time

# ==========================================
# 1. 雙機專屬 Key (iPhone & iPad)
# ==========================================
BARK_KEYS = [
    "i6XVhGwsbt2nXd9E8GFNb7",
    "EaX3yUdSfQc5b5DQLc59N3"
]

def send_piggy_alarm(title, message):
    for key in BARK_KEYS:
        url = f"https://api.day.app/{key}/{title}/{message}"
        params = {"volume": 10, "is_archive": 1, "group": "豬兜2號精選預警", "sound": "minicons"}
        try:
            requests.get(url, params=params)
        except Exception as e:
            print(f"發送失敗: {e}")

def is_market_monitoring_time():
    hk_tz = pytz.timezone('Asia/Hong_Kong')
    current_time = datetime.now(hk_tz).time()
    start_time = datetime.strptime("09:00", "%H:%M").time()
    end_time = datetime.strptime("23:30", "%H:%M").time()
    return start_time <= current_time <= end_time

# ==========================================
# 2. 雲端實時數據抓取與計分核心
# ==========================================
def fetch_cloud_data(ticker, interval="5m", period="1d"):
    try:
        df = yf.download(tickers=f"{ticker}=X", interval=interval, period=period, progress=False)
        if df.empty: return None
        df.columns = [col[0].lower() if isinstance(col, tuple) else col.lower() for col in df.columns]
        return df
    except Exception as e:
        print(f"抓取 {ticker} 雲端數據出錯: {e}")
        return None

def run_piggy_elite_scanner():
    harem_list = {
        "EURUSD": {"type": "大老婆", "rsi_lower": 30, "atr_multiplier": 1.0},
        "GBPUSD": {"type": "二老婆", "rsi_lower": 28, "atr_multiplier": 1.1},
        "USDJPY": {"type": "三老婆", "rsi_lower": 25, "atr_multiplier": 1.2},
        "AUDJPY": {"type": "情人",   "rsi_lower": 22, "atr_multiplier": 1.5}
    }

    triggered_opportunities = []

    for pair, config in harem_list.items():
        df_5m = fetch_cloud_data(pair, interval="5m", period="1d")
        if df_5m is None or len(df_5m) < 20: continue

        # 計算 RSI
        delta = df_5m['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / (loss + 1e-9)
        df_5m['rsi'] = 100 - (100 / (1 + rs))

        # 計算 ATR
        high_low = df_5m['high'] - df_5m['low']
        high_close = np.abs(df_5m['high'] - df_5m['close'].shift())
        low_close = np.abs(df_5m['low'] - df_5m['close'].shift())
        df_5m['atr'] = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1).rolling(window=14).mean()

        current_price = float(df_5m['close'].iloc[-1])
        rsi_now = float(df_5m['rsi'].iloc[-1])
        atr_now = float(df_5m['atr'].iloc[-1])

        if rsi_now < config['rsi_lower']:
            rsi_extremity = config['rsi_lower'] - rsi_now
            payout_score = atr_now * 10000
            total_worth_score = (rsi_extremity * 2.0) + (payout_score * 1.5)
            dynamic_sl_pips = round(payout_score * config['atr_multiplier'], 1)

            opportunity_detail = {
                "pair": pair,
                "score": total_worth_score,
                "title": f"⚡【精選{config['type']}】{pair} S級反手訊號！",
                "message": (
                    f"【Plan B 雲端精選】\n"
                    f"📊 當前即市價位：{round(current_price, 5)}\n"
                    f"🔥 大婆偏離得分：{round(rsi_extremity, 1)} (RSI: {round(rsi_now, 1)})\n"
                    f"💰 利潤空間 (ATR)：{round(payout_score, 1)} Pips\n"
                    f"🛡️ 建議防守空間：{dynamic_sl_pips} Pips\n"
                    f"綜合含金量：{round(total_worth_score, 1)}！"
                )
            }
            triggered_opportunities.append(opportunity_detail)

    if triggered_opportunities:
        triggered_opportunities.sort(key=lambda x: x['score'], reverse=True)
        best_choice = triggered_opportunities[0]
        send_piggy_alarm(best_choice['title'], best_choice['message'])
        print(f"🔥 【{best_choice['pair']}】含金量拔得頭籌，已發射警報！")
    else:
        print(f"🔍 [{datetime.now().strftime('%H:%M:%S')}] 市場平穩，未達 Plan B 逆轉門檻。")

# ==========================================
# 3. 無間斷自動化雷達守候
# ==========================================
print("🦾 豬兜 2 號：雲端守護雷達正式開機...")
# 測試連線
send_piggy_alarm("連線測試", "太空站點火成功！豬兜 2 號雲端掛機中！")

while True:
    if not is_market_monitoring_time():
        print(f"💤 夜間休眠時段。系統落閘...")
        time.sleep(600)
        continue

    run_piggy_elite_scanner()
    time.sleep(300) # 每 5 分鐘自動 Scan 一次
