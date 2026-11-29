#!/usr/bin/env python3
"""
raven_one.py — The Raven One's Brain (Listener Mode)
Kingdom of True Earth Walkers · Track 1, Item 2

Raven's job:
    - subscribe to kingdom/gauntlet/cmd  (Keeper commands)
    - fire the security sequence on POWER
    - publish alerts / telemetry / state back to the Kingdom

Security sequence:
    DETECT → LOCKDOWN → BUZZ → RECORD → CALL
"""

import json
import time
import paho.mqtt.client as mqtt

# ── Kingdom constants ─────────────────────────────────────────────
BROKER    = "localhost"
PORT      = 1883
KEEPALIVE = 60
CLIENT_ID = "raven-one"

TOPIC_CMD       = "kingdom/gauntlet/cmd"
TOPIC_ALERT     = "kingdom/raven/alert"
TOPIC_TELEMETRY = "kingdom/raven/telemetry"
TOPIC_STATE     = "kingdom/raven/state"

# ── State machine ─────────────────────────────────────────────────
IDLE      = "IDLE"
PATROL    = "PATROL"
ALERT     = "ALERT"
LOCKDOWN  = "LOCKDOWN"
RECORDING = "RECORDING"


class RavenOne:
    def __init__(self):
        self.state  = IDLE
        self.armed  = False
        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2, client_id=CLIENT_ID
        )
        self.client.on_connect    = self._on_connect
        self.client.on_message    = self._on_message
        self.client.on_disconnect = self._on_disconnect

    # ── Broker callbacks ─────────────────────────────────────────
    def _on_connect(self, client, userdata, flags, rc, props):
        if rc == 0:
            print(f"[BROKER] Connected to {BROKER}:{PORT}")
            client.subscribe(TOPIC_CMD, qos=1)
            print(f"[BROKER] Subscribed to {TOPIC_CMD}")
            self._publish_state()
        else:
            print(f"[BROKER] Connection refused: {rc}")

    def _on_disconnect(self, client, userdata, flags, rc, props):
        print(f"[BROKER] Disconnected (rc={rc})")

    def _on_message(self, client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode())
        except json.JSONDecodeError:
            payload = {"raw": msg.payload.decode()}

        stone  = str(payload.get("stone", "")).upper()
        detail = str(payload.get("detail", ""))
        print(f"\n[CMD] Received {stone} ({detail})")

        if stone == "POWER":
            if detail == "disarm":
                self.armed = False
                print("[CMD] Alarm DISARMED")
                self._publish_state()
            else:
                self.armed = True
                print("[CMD] Alarm ARMED — firing sequence")
                self.run_sequence()
        elif stone == "SOUL":
            print("[CMD] Link check — broker alive")
            self._publish_state()
        else:
            print(f"[CMD] Unknown stone '{stone}' — ignoring")

    # ── Publishers ───────────────────────────────────────────────
    def _publish_state(self):
        self.client.publish(
            TOPIC_STATE,
            json.dumps({"state": self.state, "armed": self.armed, "ts": time.time()}),
            qos=1,
        )

    def _publish_alert(self, stage, detail):
        self.client.publish(
            TOPIC_ALERT,
            json.dumps({
                "stage":  stage,
                "state":  self.state,
                "detail": detail,
                "ts":     time.time(),
            }),
            qos=1,
        )
        print(f"  [ALERT] {stage}: {detail}")

    def _publish_telemetry(self, event, value):
        self.client.publish(
            TOPIC_TELEMETRY,
            json.dumps({"event": event, "value": value, "ts": time.time()}),
            qos=0,
        )

    # ── The five-stage security sequence ─────────────────────────
    def detect(self):
        self.state = ALERT
        print("\n=== SECURITY SEQUENCE ===")
        print("[STAGE 1] DETECT")
        self._publish_alert("DETECT", "intruder detected on touch pad")
        self._publish_telemetry("motion", True)
        self._publish_state()

    def lockdown(self):
        self.state = LOCKDOWN
        print("[STAGE 2] LOCKDOWN — eyes red, vibration on")
        self._publish_alert("LOCKDOWN", "eyes red · vibration on")
        self._publish_state()

    def buzz(self):
        print("[STAGE 3] BUZZ — alarm tone")
        self._publish_alert("BUZZ", "alarm tone emitted")
        self._publish_telemetry("buzzer", True)

    def record(self):
        self.state = RECORDING
        print("[STAGE 4] RECORD — camera capture")
        self._publish_alert("RECORD", "snapshot capture started")
        self._publish_telemetry("recording", True)
        self._publish_state()

    def call(self):
        print("[STAGE 5] CALL — keeper notified")
        self._publish_alert("CALL", "keeper notified via kingdom/raven/alert")
        self._publish_telemetry("keeper_notified", True)

    def run_sequence(self):
        self.detect();   time.sleep(0.8)
        self.lockdown(); time.sleep(0.8)
        self.buzz();     time.sleep(0.8)
        self.record();   time.sleep(0.8)
        self.call();     time.sleep(1.0)
        self.state = IDLE
        self.armed = False
        self._publish_state()
        print("=== SEQUENCE COMPLETE — RETURNING TO IDLE ===\n")

    # ── Main loop ────────────────────────────────────────────────
    def run(self):
        print("RAVEN ONE — COMMAND & CONTROL (LISTENER MODE)")
        print("Kingdom of True Earth Walkers")
        print(f"Broker: {BROKER}:{PORT}  ·  Listening on {TOPIC_CMD}")
        print("=" * 52)

        self.client.connect(BROKER, PORT, KEEPALIVE)
        try:
            self.client.loop_forever()
        except KeyboardInterrupt:
            print("\n[BROKER] Shutting down (Ctrl+C)")
            self.client.disconnect()


if __name__ == "__main__":
    RavenOne().run()
