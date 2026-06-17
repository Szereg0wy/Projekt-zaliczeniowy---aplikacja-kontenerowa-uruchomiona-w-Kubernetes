import time
import os
import json
import paho.mqtt.client as mqtt

SYSTEM_NAME = os.getenv("SYSTEM_NAME", "Speed Monitor")
SPEED_LIMIT = float(os.getenv("SPEED_LIMIT", "120"))
INDEX="282018"
TOPIC= f"speed_{INDEX}/event"

def on_message(_, __, message):
    try:
        data = json.loads(message.payload.decode("utf-8"))
        print(f"[MQTT] Live event: {data}")
    except:
        print("[MQTT] Failed to parse message")

# MQTT client
client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id=f"dashboard_{INDEX}"
)
client.on_message = on_message
client.connect(os.getenv("MQTT_HOST"), int(os.getenv("MQTT_PORT")))
client.subscribe(TOPIC)
client.loop_start()

print(f"Dashboard started: {SYSTEM_NAME}")
print(f"Speed limit from ConfigMap: {SPEED_LIMIT} km/h")

while True:
    print("\n=== Dashboard ===")

    if not os.path.exists("/worker/worker_log.txt"):
        print("Log file not found")
        time.sleep(5)
        continue

    speeds = []
    events = []

    with open("/worker/worker_log.txt", "r") as f:
        for line in f:
            try:
                event = json.loads(line)
                events.append(event)
                speeds.append(event.get("speed"))
            except:
                pass

    avg_speed = sum(speeds) / len(speeds)
    max_speed = max(speeds)
    min_speed = min(speeds)
    over_limit = [s for s in speeds if s > SPEED_LIMIT]

    print(f"Total events: {len(speeds)}")
    print(f"Average speed: {avg_speed:.2f} km/h")
    print(f"Max speed: {max_speed} km/h")
    print(f"Min speed: {min_speed} km/h")
    print(f"Events over limit ({SPEED_LIMIT} km/h): {len(over_limit)}")

    time.sleep(10)
