import json
import requests
import paho.mqtt.publish as publish

# ================= ตั้งค่าตรงนี้ =================
BROKER = "broker.hivemq.com"
PORT = 1883
MQTT_PREFIX = "supertommo_btc"  # เช็กให้ตรงกับช่อง Prefix ในแอป Ulanzi Studio (ถ้าไม่ได้ตั้งเองให้แก้เป็น "ulanzi")
MAC_LAST4 = "e600"              # 4 ตัวท้ายของเครื่องน้องพง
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
    print(f"Sent {price_text} to {topic_prefix}/custom/{APP_NAME}")

if __name__ == "__main__":
    main()
