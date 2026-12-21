"""Standalone FastAPI demonstration of a booking event handler. Local use only."""
from threading import Lock
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Slotbook | Local event simulator")
lock = Lock()
history = {}
bookings = {}
transitions = {
    "held": {"confirm": "confirmed", "decline": "declined", "expire": "expired"},
    "confirmed": {"cancel": "cancelled"},
}


class Event(BaseModel):
    event_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,48}$")
    booking_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,48}$")
    action: Literal["hold", "confirm", "decline", "expire", "cancel"]
    slot_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,48}$")


@app.post("/events")
def handle(event: Event):
    # One process only. Use a database transaction and durable event IDs in production.
    with lock:
        if event.event_id in history:
            previous, result = history[event.event_id]
            if previous != event:
                raise HTTPException(409, "Event ID reused for different input")
            return result
        current = bookings.get(event.booking_id)
        if event.action == "hold":
            if current or any(slot == event.slot_id and state in ("held", "confirmed")
                              for slot, state in bookings.values()):
                raise HTTPException(409, "Booking ID or slot already in use")
            state = "held"
        else:
            if not current or current[0] != event.slot_id:
                raise HTTPException(404, "Booking and slot do not match")
            state = transitions.get(current[1], {}).get(event.action)
            if not state:
                raise HTTPException(409, "Invalid transition")
        bookings[event.booking_id] = (event.slot_id, state)
        result = {"booking_id": event.booking_id, "status": state}
        history[event.event_id] = (event, result)
        return result
