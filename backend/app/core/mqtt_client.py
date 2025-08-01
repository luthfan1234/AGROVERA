import paho.mqtt.client as mqtt
import json

BROKER = "broker.hivemq.com"
PORT = 1883
TOPIC = "agrovera/npk"

latest_npk_data = {}

def on_connect(client, userdata, flags, rc):
    print("✅ Connected to HiveMQ")
    client.subscribe(TOPIC)

def on_message(client, userdata, msg):
    global latest_npk_data
    try:
        payload = json.loads(msg.payload.decode())
        latest_npk_data = payload
        print(f"📩 Data diterima: {payload}")
    except Exception as e:
        print(f"⚠️ Error parsing: {e}")

def start_mqtt():
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(BROKER, PORT, 60)
    client.loop_start()
