
import os
import requests
import yfinance as yf

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

STOCKS = {
    "2330.TW": "台積電",
    "1101.TW": "台泥"

}

def get_stock_message():
    messages = ["📊 台灣股票每日通知"]

    for symbol, name in STOCKS.items():
        data = yf.download(
            symbol,
            period="5d",
            interval="1d",
            auto_adjust=True,
            progress=False
        )

        if data.empty or len(data) < 2:
            messages.append(f"\n{name}：目前無法取得股價資料")
            continue

        close = data["Close"]

        if hasattr(close, "columns"):
            close = close.iloc[:, 0]

        close = close.dropna()

        if len(close) < 2:
            messages.append(f"\n{name}：資料不足")
            continue

        latest = float(close.iloc[-1])
        previous = float(close.iloc[-2])

        change = latest - previous
        percentage = change / previous * 100
        date = data.index[-1].strftime("%Y-%m-%d")

        messages.append(
            f"\n股票：{name}（{symbol}）"
            f"\n資料日期：{date}"
            f"\n收盤價：{latest:.2f} 元"
            f"\n漲跌：{change:+.2f} 元"
            f"\n漲跌幅：{percentage:+.2f}%"
        )

    return "\n".join(messages)

def send_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    response = requests.post(
        url,
        data={"chat_id": CHAT_ID, "text": message},
        timeout=30
    )

    response.raise_for_status()

    if not response.json().get("ok"):
        raise RuntimeError("Telegram 傳送失敗")

if __name__ == "__main__":
    message = get_stock_message()
    send_telegram(message)
    print("Telegram 股票通知傳送成功")
