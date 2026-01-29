from fastapi import FastAPI
from pydantic import BaseModel
import heapq
import time

app = FastAPI(title="OPD Token Allocation Engine")

PRIORITY = {
    "EMERGENCY": 0,
    "PAID": 1,
    "FOLLOWUP": 2,
    "ONLINE": 3,
    "WALKIN": 4
}

class Token(BaseModel):
    token_id: int
    patient_type: str

class Slot:
    def __init__(self, doctor, time_slot, capacity):
        self.doctor = doctor
        self.time_slot = time_slot
        self.base_capacity = capacity
        self.capacity = capacity
        self.tokens = []
        self.checked_in = set()
        self.fairness = {}

    def add_token(self, token):
        token_data = (PRIORITY[token.patient_type], time.time(), token)

        if len(self.tokens) < self.capacity:
            heapq.heappush(self.tokens, token_data)
            return {"status": "ALLOCATED"}

        removable = sorted(
            self.tokens,
            key=lambda x: (x[0], self.fairness.get(x[2].token_id, 0)),
            reverse=True
        )[0]

        if token_data[0] < removable[0]:
            self.tokens.remove(removable)
            heapq.heapify(self.tokens)
            heapq.heappush(self.tokens, token_data)

            removed_id = removable[2].token_id
            self.fairness[removed_id] = self.fairness.get(removed_id, 0) + 1

            return {
                "status": "PREEMPTED",
                "reason": "Higher priority patient arrived",
                "removed_token": removed_id
            }

        return {"status": "WAITLISTED"}

slots = {
    "DrA_9_10": Slot("Dr A", "9–10", 3),
    "DrB_9_10": Slot("Dr B", "9–10", 2),
    "DrC_10_11": Slot("Dr C", "10–11", 2)
}

@app.get("/")
def home():
    return {"message": "OPD Token Allocation Engine Running"}

@app.post("/book-token")
def book_token(doctor_slot: str, token: Token):
    if doctor_slot not in slots:
        return {"error": "Invalid slot"}

    result = slots[doctor_slot].add_token(token)
    return {
        "doctor": slots[doctor_slot].doctor,
        "slot": slots[doctor_slot].time_slot,
        "token_id": token.token_id,
        "patient_type": token.patient_type,
        **result
    }

@app.post("/check-in")
def check_in(doctor_slot: str, token_id: int):
    slots[doctor_slot].checked_in.add(token_id)
    return {"status": "CHECKED_IN"}

@app.post("/no-show")
def no_show(doctor_slot: str, token_id: int):
    slot = slots[doctor_slot]
    for t in slot.tokens:
        if t[2].token_id == token_id:
            slot.tokens.remove(t)
            heapq.heapify(slot.tokens)
            return {"status": "NO_SHOW", "action": "Slot freed"}
    return {"error": "Token not found"}

@app.post("/doctor-delay")
def doctor_delay(doctor_slot: str, delay_minutes: int):
    slot = slots[doctor_slot]
    slot.capacity = max(1, slot.base_capacity - delay_minutes // 10)
    return {"doctor": slot.doctor, "new_capacity": slot.capacity}

@app.post("/staff-override")
def staff_override(doctor_slot: str, token: Token, reason: str):
    slots[doctor_slot].tokens.append((0, time.time(), token))
    return {"status": "OVERRIDE_ALLOCATED", "reason": reason}

@app.get("/slots")
def view_slots():
    return {
        k: {
            "doctor": v.doctor,
            "slot": v.time_slot,
            "capacity": v.capacity,
            "current_tokens": len(v.tokens)
        }
        for k, v in slots.items()
    }
