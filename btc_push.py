import json
import time
import requests
import paho.mqtt.publish as publish

# ================= ตั้งค่าตรงนี้ =================
BROKER = "broker.emqx.io"       # เช็กให้ตรงกับในแอป Ulanzi Studio
PORT = 1883
MQTT_PREFIX = "btc_price"       # เช็กให้ตรงกับช่อง Prefix ในแอป Ulanzi Studio
MAC_LAST4 = "e600"              # 4 ตัวท้ายของเครื่อง

COLOR_UP = "#86EFAC"            # เขียวพาสเทล (ราคาขึ้น)
COLOR_DOWN = "#FCA5A5"          # แดงพาสเทล (ราคาลง)
COLOR_WHITE = "#FFFFFF"         # สีขาว
# ==============================================

def get_btc_data():
    url = "https://api.exchange.coinbase.com/products/BTC-USD/stats"
    res = requests.get(url, timeout=10)
    res.raise_for_status()
    data = res.json()
    price = float(data["last"])
    open_price = float(data["open"])
    color = COLOR_UP if price >= open_price else COLOR_DOWN
    return f"{price:.0f}", color

def get_xau_data():
    try:
        url = "https://query1.finance.yahoo.com/v8/finance/chart/XAUUSD=X?interval=1d&range=2d"
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(url, headers=headers, timeout=10)
        res.raise_for_status()
        meta = res.json()["chart"]["result"][0]["meta"]
        price = float(meta["regularMarketPrice"])
        prev_close = float(meta["chartPreviousClose"])
    except Exception:
        url = "https://api.exchange.coinbase.com/products/PAXG-USD/stats"
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        data = res.json()
        price = float(data["last"])
        prev_close = float(data["open"])

    color = COLOR_UP if price >= prev_close else COLOR_DOWN
    return f"{price:.0f}", color

def get_block_height():
    url = "https://mempool.space/api/blocks/tip/height"
    res = requests.get(url, timeout=10)
    res.raise_for_status()
    height = int(res.text.strip())
    return f"{height}"

def main():
    topic_prefix = f"{MQTT_PREFIX}_{MAC_LAST4.lower()}"

    # 1. หน้า BTC (บน: BTCUSD สีขาว / ล่าง: ราคา เขียว-แดงพาสเทล)
    btc_price, btc_color = get_btc_data()
    btc_payload = {
        "text": [
            {
                "content": "BTCUSD",
                "fontHeight": 5,
                "color": COLOR_WHITE,
                "align": "center",
                "valign": "middle",
                "rect": [0, 0, 52, 8],
                "charSpacing": 1
            },
            {
                "content": btc_price,
                "fontHeight": 5,
                "color": btc_color,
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
    print(f"Sent BTCUSD: {btc_price} ({btc_color})")
    time.sleep(1)

    # 2. หน้า XAU (บน: XAUUSD สีขาว / ล่าง: ราคา เขียว-แดงพาสเทล)
    xau_price, xau_color = get_xau_data()
    xau_payload = {
        "text": [
            {
                "content": "XAUUSD",
                "fontHeight": 5,
                "color": COLOR_WHITE,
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
    time.sleep(1)

    # 3. หน้า Block Height (6 หลักใช้ฟอนต์ 10 / ถ้าขึ้น 7 หลักลดเป็นฟอนต์ 8 อัตโนมัติ)
    block_height = get_block_height()
    block_font = 8 if len(block_height) >= 7 else 10
    block_payload = {
        "text": [
            {
                "content": block_height,
                "fontHeight": block_font,
                "color": COLOR_WHITE,
                "align": "center",
                "valign": "middle",
                "rect": [0, 0, 52, 16],
                "charSpacing": 1
            }
        ]
    }
    publish.single(
        topic=f"{topic_prefix}/custom/block",
        payload=json.dumps(block_payload),
        hostname=BROKER,
        port=PORT
    )
    print(f"Sent Block Height: {block_height} (fontHeight: {block_font})")

if __name__ == "__main__":
    main()
