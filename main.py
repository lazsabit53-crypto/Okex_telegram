import requests
import time
import os
from datetime import datetime

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
OKX_URL = "https://www.okx.com/api/v5/tradingBot/signal/trigger"
SIGNAL_TOKEN = os.getenv("SIGNAL_TOKEN")
INSTRUMENT = "SOL-USDT-SWAP"

last_update_id = None

def get_updates():
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
    params = {"offset": last_update_id + 1 if last_update_id else None}
    res = requests.get(url, params=params)
    return res.json()

def send_okx_signal(action):
    data = {
        "action": action,
        "instrument": INSTRUMENT,
        "signalToken": SIGNAL_TOKEN,
        "timestamp": str(int(time.time())),
        "maxLag": "300",
        "orderType": "market",
        "investmentType": "percentage_balance",
        "amount": "100"
    }
    res = requests.post(OKX_URL, json=data)
    print(f"📤 {action} sinyali OKX'e gönderildi, durum: {res.status_code}")
    print(res.text)

def send_telegram_message(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": msg}
    requests.post(url, data=data)

send_telegram_message("🤖 OKX köprü botu Render'da çalışıyor! Komut gönder: ENTER_LONG veya EXIT_LONG")

while True:
    updates = get_updates()
    if updates.get("result"):
        for update in updates["result"]:
            global last_update_id
            last_update_id = update["update_id"]
            text = update.get("message", {}).get("text", "").strip().upper()
            if text in ["ENTER_LONG", "EXIT_LONG"]:
                send_okx_signal(text)
                send_telegram_message(f"📡 OKX'e gönderildi: {text}")
            elif text:
                send_telegram_message("⚠️ Geçerli komut değil. Kullan: ENTER_LONG veya EXIT_LONG")
    time.sleep(5)
