import json
import time
import requests
import paho.mqtt.publish as publish

# ================= ตั้งค่าตรงนี้ =================
BROKER = "broker.emqx.io"       # เช็กให้ตรงกับในแอป Ulanzi Studio
PORT = 1883
MQTT_PREFIX = "btc_price"       # เช็กให้ตรงกับช่อง Prefix ในแอป Ulanzi Studio
MAC_LAST4 = "e600"              # 4 ตัวท้ายของเครื่อง

COLOR_UP = "#22E58B"            # เขียวมินต์ (ราคาขึ้น)
COLOR_DOWN = "#FF4D4D"          # แดงส้ม (ราคาลง)
# ==============================================

def get_btc_data():
    # ใช้ Coinbase Exchange Stats เพื่อเทียบราคาล่าสุด (last) กับ 24 ชม. ก่อน (open)
    url = "https://api.exchange.coinbase.com/products/BTC-USD/stats"
    res = requests.get(url, timeout=10)
    res.raise_for_status()
    data = res.json()
    price = float(data["last"])
    open_price = float(data["open"])
    color = COLOR_UP if price >= open_price else COLOR_DOWN
    return f"{price:.0f} USD", color

def get_block_height():
    url = "https://mempool.space/api/blocks/tip/height"
    res = requests.get(url, timeout=10)
    res.raise_for_status()
    height = int(res.text.strip())
    return f"#{height}"

def get_xau_data():
    try:
        # ดึงราคาทองคำ Spot (XAU/USD) เทียบราคาปิดเมื่อวานจาก Yahoo Finance
        url = "https://query1.finance.yahoo.com/v8/finance/chart/XAUUSD=X?interval=1d&range=2d"
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(url, headers=headers, timeout=10)
        res.raise_for_status()
        meta = res.json()["chart"]["result"][0]["meta"]
        price = float(meta["regularMarketPrice"])
        prev_close = float(meta["chartPreviousClose"])
    except Exception:
        # ตัวสำรองหาก Yahoo Finance ขัดข้อง (อ้างอิงราคาทองคำ PAXG บน Coinbase)
        url = "https://api.exchange.coinbase.com/products/PAXG-USD/stats"
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        data = res.json()
        price = float(data["last"])
        prev_close = float(data["open"])

    color = COLOR_UP if price >= prev_close else COLOR_DOWN
    return f"{price:.0f}", color

def main():
    topic_prefix = f"{MQTT_PREFIX}_{MAC_LAST4.lower()}"

    # 1. อัปเดตแอป BTC (ราคาเขียวมินต์/แดงส้ม / Block Height สีส้ม)
    btc_price, btc_color = get_btc_data()
    block_height = get_block_height()
    btc_payload = {
        "text": [
            {
                "content": btc_price,
                "fontHeight": 5,
                "color": btc_color,
                "align": "center",
                "valign": "middle",
                "rect": [0, 0, 52, 8],
                "charSpacing": 1
            },
            {
                "content": block_height,
                "fontHeight": 5,
                "color": "#F7931A",
                "align": "center",
                "valign": "middle",
                "rect": [0, 8, 52, 8],
                "charSpacing": 1
            }
        ]
    }
    publish.single(
        topic=f"{topic_prefix}/custom/btc",
        payload=json.dumps(btc_payload),
        hostname=BROKER,
        port=PORT
    )
    print(f"Sent BTC: {btc_price} ({btc_color}) | {block_height}")
    time.sleep(1)

    # 2. อัปเดตแอป XAU (XAUUSD สีทอง / ราคาเขียวมินต์/แดงส้ม)
    xau_price, xau_color = get_xau_data()
    xau_payload = {
        "text": [
            {
                "content": "XAUUSD",
                "fontHeight": 5,
                "color": "#FFD700",
                "align": "center",
                "valign": "middle",
                "rect": [0, 0, 52, 8],
                "charSpacing": 1
            },
            {
                "content": xau_price,
                "fontHeight": 5,
                "color": xau_color,
                "align": "center",
                "valign": "middle",
                "rect": [0, 8, 52, 8],
                "charSpacing": 1
            }
        ]
    }
    publish.single(
        topic=f"{topic_prefix}/custom/xau",
        payload=json.dumps(xau_payload),
        hostname=BROKER,
        port=PORT
    )
    print(f"Sent XAUUSD: {xau_price} ({xau_color})")

if __name__ == "__main__":
    main()
