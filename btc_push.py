import json
import paho.mqtt.client as mqtt
import requests

BROKER = "broker.hivemq.com"
PORT = 1883
TOPIC = "supertommo_btc/custom"


def fetch_and_publish():
  url = "https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT"
  res = requests.get(url, timeout=10).json()
  price = float(res["price"])

  payload = {
      "text": f"BTC ${price:,.0f}",
      "color": "#F7931A",
      "duration": 300,
  }

  client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
  client.connect(BROKER, PORT, 60)
  client.loop_start()
  info = client.publish(TOPIC, json.dumps(payload), qos=1)
  info.wait_for_publish()
  client.loop_stop()
  client.disconnect()
  print(f"Published to {TOPIC}: {payload['text']}")


if __name__ == "__main__":
  fetch_and_publish()
