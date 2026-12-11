import json
import time
import requests
import paho.mqtt.publish as publish

# ================= ตั้งค่าตรงนี้ =================
BROKER = "broker.emqx.io"       # เช็กให้ตรงกับในแอป Ulanzi Studio
PORT = 1883
MQTT_PREFIX = "btc_price"       # เช็กให้ตรงกับช่อง Prefix ในแอป Ulanzi Studio
MAC_LAST4 = "e600"              # 4 ตัวท้ายของเครื่อง
# ==============================================

def get_btc_price():
    url = "https://api.coinbase.com/v2/prices/BTC-USD/spot"
    res = requests.get(url, timeout=10)
    res.raise_for_status()
    price = float(res.json()["data"]["amount"])
    return f"{price:.0f} USD"

def get_block_height():
    url = "https://mempool.space/api/blocks/tip/height"
    res = requests.get(url, timeout=10)
    res.raise_for_status()
    height = int(res.text.strip())
    return f"#{height}"

def get_xau_price():
    try:
        url = "https://api.gold-api.com/price/XAU"
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        price = float(res.json()["price"])
    except Exception:
        # ตัวสำรองหาก API หลักขัดข้อง (อ้างอิงราคาทองคำ PAXG)
        url = "https://api.coinbase.com/v2/prices/PAXG-USD/spot"
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        price = float(res.json()["data"]["amount"])
    return f"{price:.0f}"

def main():
    topic_prefix = f"{MQTT_PREFIX}_{MAC_LAST4.lower()}"

    # 1. อัปเดตแอป BTC (2 บรรทัด: ราคาสีขาว / Block Height สีส้ม)
    btc_price = get_btc_price()
    block_height = get_block_height()
    btc_payload = {
        "text": [
            {
                "content": btc_price,
                "fontHeight": 5,
                "color": "#FFFFFF",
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
    print(f"Sent BTC: {btc_price} | {block_height}")
    time.sleep(1)

    # 2. อัปเดตแอป XAU (2 บรรทัด: XAUUSD สีทอง / ราคาสีขาว)
    xau_price = get_xau_price()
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
                "color": "#FFFFFF",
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
    print(f"Sent XAUUSD: {xau_price}")

if __name__ == "__main__":
    main()
