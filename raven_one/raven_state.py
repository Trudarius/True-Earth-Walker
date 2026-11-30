"""
raven_state.py — The RCU's brain, first skeleton.
Pure Python. No MQTT. No hardware.
Track 1, item 1 — IDLE / PATROL / ALERT / LOCKDOWN / RECORDING
"""

# The five states — the RCU's moods
IDLE      = "IDLE"       # on the perch, waiting, eyes soft
PATROL    = "PATROL"     # watching, scanning, on duty
ALERT     = "ALERT"      # something's wrong — eyes red, vibration
LOCKDOWN  = "LOCKDOWN"   # grabbed — rigid, clamped, plays dead
RECORDING = "RECORDING"  # the bird is the witness — camera rolling

# The legal moves — a transition table.
# key = current state, value = set of states it may move to.
TRANSITIONS = {
    IDLE:      {PATROL, ALERT},
    PATROL:    {IDLE, ALERT},
    ALERT:     {IDLE, LOCKDOWN},          # false alarm OR grab confirmed
    LOCKDOWN:  {IDLE, RECORDING},         # keeper disarms OR grab confirmed
    RECORDING: {IDLE, ALERT, LOCKDOWN},   # recovered OR put back OR struggling
}

class RavenState:
    def __init__(self):
        self.state = IDLE
        self.history = [IDLE]

    def can(self, new_state):
        return new_state in TRANSITIONS[self.state]

    def transition(self, new_state):
        if not self.can(new_state):
            print(f"REFUSED: {self.state} -> {new_state}")
            return False
        print(f"{self.state} -> {new_state}")
        self.state = new_state
        self.history.append(new_state)
        return True


if __name__ == "__main__":
    r = RavenState()

    # A day in the life
    r.transition(PATROL)       # keeper commands patrol
    r.transition(ALERT)        # something moves
    r.transition(LOCKDOWN)     # grabbed
    r.transition(RECORDING)    # confirmed — camera rolling
    r.transition(ALERT)        # thief puts it back — mercy path
    r.transition(IDLE)         # keeper recovers it

    # The wall holds
    r.transition(RECORDING)    # REFUSED — IDLE can't jump to RECORDING
    r.transition(PATROL)       # legal again

    print("History:", r.history)
