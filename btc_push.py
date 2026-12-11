import json
import time
import requests
import paho.mqtt.publish as publish

# ================= ตั้งค่าตรงนี้ =================
BROKER = "broker.emqx.io"       # เช็กให้ตรงกับในแอป Ulanzi Studio
PORT = 1883
MQTT_PREFIX = "btc_price"       # เช็กให้ตรงกับช่อง Prefix ในแอป Ulanzi Studio
MAC_LAST4 = "e600"              # 4 ตัวท้ายของเครื่อง
APP_NAME = "btc"                # ชื่อ Custom App
# ==============================================

def get_btc_price():
    url = "https://api.coinbase.com/v2/prices/BTC-USD/spot"
    res = requests.get(url, timeout=10)
    res.raise_for_status()
    price = float(res.json()["data"]["amount"])
    return f"{price:,.0f} USD"

def get_block_height():
    url = "https://mempool.space/api/blocks/tip/height"
    res = requests.get(url, timeout=10)
    res.raise_for_status()
    height = int(res.text.strip())
    return f"#{height:,}"

def main():
    price_text = get_btc_price()
    block_text = get_block_height()
    topic_prefix = f"{MQTT_PREFIX}_{MAC_LAST4.lower()}"

    # 1. ส่งข้อมูล 2 บรรทัด (ราคาสีขาว / Block Height สีส้ม)
    payload = {
        "text": [
            {
                "content": price_text,
                "fontHeight": 5,
                "color": "#FFFFFF",
                "align": "center",
                "valign": "middle",
                "rect": [0, 0, 52, 8],
                "charSpacing": 1
            },
            {
                "content": block_text,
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
        topic=f"{topic_prefix}/custom/{APP_NAME}",
        payload=json.dumps(payload),
        hostname=BROKER,
        port=PORT
    )
    time.sleep(1)

    # 2. สั่งสลับหน้าจอมาที่แอป "btc"
    publish.single(
        topic=f"{topic_prefix}/switchDiyApp",
        payload=json.dumps({"name": APP_NAME}),
        hostname=BROKER,
        port=PORT
    )
    print(f"Sent {price_text} | {block_text} to {topic_prefix}/custom/{APP_NAME}")

if __name__ == "__main__":
    main()
