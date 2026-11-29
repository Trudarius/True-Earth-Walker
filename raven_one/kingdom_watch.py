#!/usr/bin/env python3
"""kingdom_watch.py — listens to every Raven One message on the wire."""
import paho.mqtt.client as mqtt

def on_connect(c, u, f, rc, p):
    print(f"[WATCH] connected rc={rc}")
    c.subscribe("kingdom/raven/#")

def on_message(c, u, msg):
    print(f"{msg.topic:28s}  {msg.payload.decode()}")

c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="kingdom-watch")
c.on_connect = on_connect
c.on_message = on_message
c.connect("localhost", 1883, 60)
print("[WATCH] listening on kingdom/raven/# ...")
c.loop_forever()
