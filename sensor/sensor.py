import os
import threading
import paho.mqtt.client as mqtt
import random
import time
import json
import sys

INDEX = "282018"

def event_generator(vehicle_id):
    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id=f"sensor_{vehicle_id}_{INDEX}"
    )
    client.connect(os.getenv("MQTT_HOST"), int(os.getenv("MQTT_PORT")))
    topic = f"speed_{INDEX}/event"

    while True:
        event = {
            "vehicle_id": vehicle_id,
            "speed": round(random.uniform(0, 160),2),
            "timestamp": time.time() # Zawsze liczone od 1.1.1970
        }
        msg = json.dumps(event)
        print(f"[Sensor {vehicle_id}] Message: {msg}")
        client.publish(topic=topic, payload=msg)
        print(f"[Sensor {vehicle_id}] Event sent")
        time.sleep(random.uniform(0.5, 1))

sensor_id = os.getenv("POD_NAME", "unknown")
event_generator(sensor_id)
