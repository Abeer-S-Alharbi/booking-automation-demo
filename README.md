# Slotbook | Reservation automation

**Abeer Alharbi · Python, FastAPI, webhooks and bilingual booking flows**

A customer asks for a 4 PM appointment. The front desk declines it. Can the next customer book 4 PM, or does the system still think the slot is taken?

That was a real edge case in a two-branch WhatsApp booking project I built. This public, AI-assisted reconstruction lets you try it from both sides. All names and records here are synthetic.

![Guest booking and front desk showing a temporary hold for the same appointment](preview.png)

## Try it in 60 seconds

Download and open [index.html](index.html) in a browser. No signup, API keys or build step. If GitHub shows the source, use **Download raw file** and open the downloaded file.

1. Click **Request appointment**. The selected time becomes unavailable.
2. Click **Decline** at the front desk. The same time becomes available again.
3. Select it again, request it, then choose **Confirm**. Advance the clock by 30 minutes. The confirmed slot stays reserved.
4. Click **Cancel** to release it. Try another request and advance the clock without confirming. The temporary hold expires.
5. Toggle **العربية** to try the guest flow in Arabic. **Reset demo** restores the sample records.

## What I built for the client

I developed an Arabic and English WhatsApp booking flow for two branches. Customers select a branch, services, staff member and time. A Python service on Google Cloud Run handles WhatsApp Cloud API events through FastAPI, creates appointments in Google Calendar and records booking details in Google Sheets.

I used message IDs to detect duplicate deliveries and temporary holds to protect pending appointments. During testing, I found and corrected how the system handled a time slot after a booking request was declined.

## How I used AI

I used ChatGPT to help debug the original booking flow and tested the behavior through bookings and cancellations. I also used AI to create this public reconstruction, including the browser interface and regression tests. The reservation rules are deterministic. No language model decides whether a slot is available.

## Explore the code

Each example runs independently. The browser keeps state in memory and does not call the API. No part of this demo connects to the client's systems.

| File | Purpose |
| --- | --- |
| [index.html](index.html) | Guest and staff views, simulated clock, activity log and counters |
| [api.py](api.py) | Standalone FastAPI example of state transitions and duplicate-event handling |
| [test_api.py](test_api.py) | Four regression tests covering retries, conflicts, decline, expiry and cancellation |
| [branch-summary.json](branch-summary.json) | Optional n8n learning exercise with four synthetic records, separate from the original deployment |

### Run the API locally

Use Python 3.11+ in a fresh virtual environment. Run these commands from the repository folder.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Visit http://127.0.0.1:8000/docs and try **POST /events** with this payload.

```json
{"event_id":"evt1","booking_id":"B1","slot_id":"north-noor-1600","action":"hold"}
```

Repeat it to get the original result. Use a new event ID for each new action. Try a second booking ID on that slot to see a 409 conflict. Decline B1 and try a fresh hold for B2. Expiry is an explicit event in this API example.

The simulator uses a single process, temporary memory and synthetic slot IDs. It has no authentication, scheduling service or external integrations. Keep it local.

### Optional n8n exercise

Import [branch-summary.json](branch-summary.json) into a new n8n workflow. Run it manually and open **Branch summary**. North should have one confirmed booking and one hold. South should have one confirmed booking and one released slot. Change the North hold to confirmed in **Example bookings** and run again. No credentials are needed for these nodes.

## What I would change next

I would store booking state and processed event IDs in a transactional database. I would also track calendar and spreadsheet writes separately, so a failed spreadsheet update can be retried without creating a second calendar event. Before rollout, I would test simultaneous requests for the same slot and measure how often staff have to reconcile records manually.
