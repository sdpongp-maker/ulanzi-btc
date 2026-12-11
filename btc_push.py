import json
import time
import requests
import paho.mqtt.publish as publish

# ================= ตั้งค่าตรงนี้ =================
BROKER = "broker.hivemq.com"
PORT = 1883
MQTT_PREFIX = "supertommo_btc"  # ต้องตรงกับช่อง Prefix ในแอป Ulanzi Studio เป๊ะๆ (เช่น "ulanzi" หรือ "supertommo_btc")
MAC_LAST4 = "e600"              # 4 ตัวท้ายจาก ccc4b2c7e600
APP_NAME = "btc"                # ชื่อ Custom App
# ==============================================

def get_btc_price():
    url = "https://api.coinbase.com/v2/prices/BTC-USD/spot"
    res = requests.get(url, timeout=10)
    res.raise_for_status()
    price = float(res.json()["data"]["amount"])
    return f"${price:,.0f}"

def main():
    price_text = get_btc_price()
    topic_prefix = f"{MQTT_PREFIX}_{MAC_LAST4.lower()}"
    
    # 1. สั่งสลับหน้าจอ TC002 มาที่ Custom App ชื่อ "btc" ก่อน
    publish.single(
        topic=f"{topic_prefix}/switchDiyApp",
        payload=json.dumps({"name": APP_NAME}),
        hostname=BROKER,
        port=PORT
    )
    time.sleep(1)

    # 2. ส่งข้อมูลราคาเข้าไปแสดงผล
    payload = {
        "text": [
            {
                "content": price_text,
                "fontHeight": 10,
                "x": 0,
                "y": 0,
                "color": "#F7931A",
                "align": "center",
                "valign": "middle",
                "rect": [0, 0, 52, 16],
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
    print(f"Switched & Sent {price_text} to {topic_prefix}/custom/{APP_NAME}")

if __name__ == "__main__":
    main()
