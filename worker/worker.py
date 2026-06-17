import os
import queue
import sys
import threading
import paho.mqtt.client as mqtt
import time
import json

INDEX = "282018"
topic = f"speed_{INDEX}/event"
event_queue = queue.Queue()
counter = 0

def on_message(_, __, message):
    global counter
    counter += 1
    data = json.loads(message.payload.decode("utf-8")) 
    print(f"Worker recived message: {data}")
    event_queue.put(data)
    print(f"Message added to queue. Current queue size: {event_queue.qsize()}. Total messages received: {counter}")

def worker(worker_id):
    while True:
        event: dict = event_queue.get()
        speed = event.get("speed", None)
        
        with open(f"/worker/worker_log.txt", "a") as log_file:
            log_file.write(f"{json.dumps(event)}\n")
        if speed is None:
            print(f"[Worker {worker_id}] Missing speed value")           
        elif speed > 120:
            print(f"[Worker {worker_id}] Detected high speed: {speed} km/h from source {event.get('vehicle_id')} at {event.get('timestamp')}")
        elif speed < 5:
            print(f"[Worker {worker_id}] Vehicle stopped or driving very slow: {speed} km/h from source {event.get('vehicle_id')} at {event.get('timestamp')}")
        else:
            print(f"[Worker {worker_id}] Speed is OK: {speed} km/h")

        time.sleep(0.1) 
        event_queue.task_done()

worker_id = os.getenv("POD_NAME", "unknown")
threading.Thread(target=worker, args=(worker_id, ), daemon=True).start()


client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id=f"worker_{worker_id}_{INDEX}"
    )

client.on_message = on_message
client.connect(os.getenv("MQTT_HOST"), int(os.getenv("MQTT_PORT")))
client.subscribe(topic)
client.loop_forever()
