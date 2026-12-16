import os, requests, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io
from datetime import datetime
TOKEN = os.getenv('BOT_TOKEN')
CHAT_ID = os.getenv('CHAT_ID')
def get_data(symbol):
    url = f"https://api.bybit.com/v5/market/kline?category=spot&symbol={symbol}&interval=60&limit=100"
    r = requests.get(url, timeout=20).json()
    data = r['result']['list']
    closes = [float(x[4]) for x in data]
    closes.reverse()
    return closes
    closes.reverse()
    return closes
def make_chart(symbol, closes):
    plt.figure(figsize=(8,4))
    plt.plot(closes, color='#00ff88', linewidth=2)
    plt.title(f"{symbol} - 1H", color='white')
    plt.grid(True, alpha=0.3)
    plt.gca().set_facecolor('#111111')
    plt.gcf().set_facecolor('#111111')
    plt.tick_params(colors='white')
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    plt.close()
    buf.seek(0)
    return buf
def send_photo(buf, caption):
    url = f"https://api.telegram.org/bot{TOKEN}/sendPhoto"
    files = {'photo': ('chart.png', buf)}
    data = {'chat_id': CHAT_ID, 'caption': caption, 'parse_mode': 'HTML'}
    print(requests.post(url, files=files, data=data, timeout=30).text)
def send_msg(text):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    print(requests.post(url, json={'chat_id': CHAT_ID, 'text': text, 'parse_mode': 'HTML'}, timeout=20).text)
pairs = [('BTCUSDT','BTC'), ('ETHUSDT','ETH'), ('SOLUSDT','SOL'), ('XRPUSDT','XRP')]
msg = f"<b>🔥 PRIVATE LIQUIDITY SIGNAL</b>\n🕐 {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}\n\n"
for sym, name in pairs:
    try:
        closes = get_data(sym)
        price = closes[-1]
        change = (closes[-1]-closes[-24])/closes[-24]*100 if len(closes)>=24 else 0
        bias = "🟢 LONG" if change > 0 else "🔴 SHORT"
        msg += f"<b>{name}:</b> ${price:,.2f} ({change:+.2f}%) {bias}\n"
        send_photo(make_chart(sym, closes), f"<b>{name} ${price:,.2f}</b> | 24h {change:+.2f}% | {bias}")
    except Exception as e:
        print(f"Error {sym}: {e}")
        msg += f"<b>{name}:</b> Error\n"
msg += "\n⚠️ Not financial advice. Manage risk."
send_msg(msg)
print("B9 Check Done")
