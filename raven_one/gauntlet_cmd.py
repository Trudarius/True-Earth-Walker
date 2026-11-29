#!/usr/bin/env python3
"""
gauntlet_cmd.py — The Keeper's Hand
Kingdom of True Earth Walkers · Track 1, Item 2

The Gauntlet's job:
    - publish Keeper commands on  kingdom/gauntlet/cmd
    - listen to Raven's alerts / telemetry / state
    - show the round trip coming home

Demo: fires POWER (arm alarm), waits, closes clean.
"""

import json
import time
import paho.mqtt.client as mqtt

BROKER    = "localhost"
PORT      = 1883
KEEPALIVE = 60
CLIENT_ID = "gauntlet"

TOPIC_CMD       = "kingdom/gauntlet/cmd"
TOPIC_ALERT     = "kingdom/raven/alert"
TOPIC_TELEMETRY = "kingdom/raven/telemetry"
TOPIC_STATE     = "kingdom/raven/state"

# The six Power Stones as command constants
CMD_MIND    = "MIND"      # query NOMAD
CMD_SPACE   = "SPACE"     # send command (look, come, guard)
CMD_REALITY = "REALITY"   # snapshot
CMD_POWER   = "POWER"     # arm/disarm — fires the security sequence
CMD_SOUL    = "SOUL"      # link check
CMD_TIME    = "TIME"      # timer, patrol, wake


class Gauntlet:
    def __init__(self):
        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2, client_id=CLIENT_ID
        )
        self.client.on_connect    = self._on_connect
        self.client.on_message    = self._on_message
        self.client.on_disconnect = self._on_disconnect

    def _on_connect(self, client, userdata, flags, rc, props):
        if rc == 0:
            print(f"[GAUNTLET] Connected to {BROKER}:{PORT}")
            client.subscribe(TOPIC_ALERT,     qos=1)
            client.subscribe(TOPIC_STATE,     qos=1)
            client.subscribe(TOPIC_TELEMETRY, qos=0)
            print(f"[GAUNTLET] Listening on kingdom/raven/#")
        else:
            print(f"[GAUNTLET] Connect refused rc={rc}")

    def _on_disconnect(self, client, userdata, flags, rc, props):
        print(f"[GAUNTLET] Disconnected (rc={rc})")

    def _on_message(self, client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode())
        except json.JSONDecodeError:
            payload = msg.payload.decode()

        if msg.topic == TOPIC_ALERT:
            print(f"  << ALERT  [{payload['stage']}] {payload['detail']}")
        elif msg.topic == TOPIC_STATE:
            print(f"  << STATE  {payload['state']}  (armed={payload.get('armed')})")
        elif msg.topic == TOPIC_TELEMETRY:
            print(f"  << TELEM  {payload['event']} = {payload['value']}")

    def send(self, stone, detail=""):
        msg = json.dumps({"stone": stone, "detail": detail, "ts": time.time()})
        self.client.publish(TOPIC_CMD, msg, qos=1)
        print(f"  >> CMD    {stone} ({detail})")

    def run(self):
        print("THE GAUNTLET — KEEPER'S HAND")
        print("Kingdom of True Earth Walkers")
        print("=" * 52)

        self.client.connect(BROKER, PORT, KEEPALIVE)
        self.client.loop_start()
        time.sleep(1)

        print("\n[DEMO] Firing POWER — arming alarm\n")
        self.send(CMD_POWER, "arm")

        time.sleep(10)   # let the full sequence play out and alerts come home

        print("\n[GAUNTLET] Closing clean.")
        self.client.loop_stop()
        self.client.disconnect()


if __name__ == "__main__":
    Gauntlet().run()
