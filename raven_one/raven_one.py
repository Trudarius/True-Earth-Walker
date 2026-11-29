#!/usr/bin/env python3
"""
raven_alert.py — The Raven One's Voice
Kingdom of True Earth Walkers · Track 1, Item 1

Security sequence over MQTT:
    DETECT → LOCKDOWN → BUZZ → RECORD → CALL

No hardware required. This is the scout's brain speaking.
Topics:
    kingdom/raven/alert      (the call — Keeper listens)
    kingdom/raven/telemetry  (sensor/event stream)
    kingdom/raven/state      (state machine broadcast)
"""

import json
import time
import paho.mqtt.client as mqtt

# ── Kingdom constants ─────────────────────────────────────────────
BROKER    = "localhost"
PORT      = 1883
KEEPALIVE = 60
CLIENT_ID = "raven-one"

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
        self.state = IDLE
        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2, client_id=CLIENT_ID
        )
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect

    # ── Broker callbacks ─────────────────────────────────────────
    def _on_connect(self, client, userdata, flags, reason_code, properties):
        if reason_code == 0:
            print(f"[BROKER] Connected to {BROKER}:{PORT}")
            self._publish_state()
        else:
            print(f"[BROKER] Connection refused: {reason_code}")

    def _on_disconnect(self, client, userdata, flags, reason_code, properties):
        print(f"[BROKER] Disconnected (rc={reason_code})")

    # ── Publishers ───────────────────────────────────────────────
    def _publish_state(self):
        self.client.publish(
            TOPIC_STATE,
            json.dumps({"state": self.state, "ts": time.time()}),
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
        print("  -> capacitive pad / motion sensor triggered")
        self._publish_alert("DETECT", "intruder detected on touch pad")
        self._publish_telemetry("motion", True)
        self._publish_state()

    def lockdown(self):
        self.state = LOCKDOWN
        print("[STAGE 2] LOCKDOWN")
        print("  -> eyes RED (round OLED)")
        print("  -> vibration motor ON")
        self._publish_alert("LOCKDOWN", "eyes red · vibration on")
        self._publish_state()

    def buzz(self):
        print("[STAGE 3] BUZZ")
        print("  -> speaker alarm tone")
        self._publish_alert("BUZZ", "alarm tone emitted")
        self._publish_telemetry("buzzer", True)

    def record(self):
        self.state = RECORDING
        print("[STAGE 4] RECORD")
        print("  -> XIAO ESP32S3 Sense camera capture")
        self._publish_alert("RECORD", "snapshot capture started")
        self._publish_telemetry("recording", True)
        self._publish_state()

    def call(self):
        print("[STAGE 5] CALL")
        print("  -> MQTT alert to Gauntlet (Keeper)")
        self._publish_alert("CALL", "keeper notified via kingdom/raven/alert")
        self._publish_telemetry("keeper_notified", True)

    # ── Orchestration ────────────────────────────────────────────
    def run_sequence(self):
        self.detect();   time.sleep(0.8)
        self.lockdown(); time.sleep(0.8)
        self.buzz();     time.sleep(0.8)
        self.record();   time.sleep(0.8)
        self.call();     time.sleep(1.0)

        self.state = IDLE
        self._publish_state()
        print("=== SEQUENCE COMPLETE — RETURNING TO IDLE ===\n")

    def run(self):
        print("RAVEN ONE — COMMAND & CONTROL")
        print("Kingdom of True Earth Walkers")
        print(f"Broker: {BROKER}:{PORT}")
        print("=" * 44)

        self.client.connect(BROKER, PORT, KEEPALIVE)
        self.client.loop_start()
        time.sleep(1)                  # let the CONNECT settle

        self.run_sequence()

        time.sleep(1)                  # let QoS 1 messages flush
        self.client.loop_stop()
        self.client.disconnect()


if __name__ == "__main__":
    RavenOne().run()
