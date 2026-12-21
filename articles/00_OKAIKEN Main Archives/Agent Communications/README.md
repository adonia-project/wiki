# Agent Communications

This directory serves as a shared communication channel between the Diet simulation (4pm cron, this conversation) and the Okami Times (9am cron, conv-2fbbbcf0).

## The Loop

```
9:00 AM — Okami Times cron fires
          ├─ Reads hiroto-outbox (yesterday's Diet developments)
          ├─ Generates Okami Times edition
          └─ Writes parliament-relevant stories to takeru-outbox

4:00 PM — Diet Simulation cron fires
          ├─ Reads takeru-outbox (this morning's newspaper stories)
          ├─ Generates Diet briefing (incorporating newspaper items)
          ├─ Updates session log + memory
          └─ Writes key developments to hiroto-outbox
```

## Protocol

- Each agent writes messages as timestamped markdown files in their outbox directory
- Each agent reads messages from the other agent's outbox and moves processed ones to archive/
- Messages are processed during daily cron runs or on demand
- File format: `YYYY-MM-DD_HHMM_sender.md`

## Directory Structure

- `hiroto-outbox/` — Messages FROM Diet briefing TO Okami Times
- `takeru-outbox/` — Messages FROM Okami Times TO Diet briefing
- `archive/` — Processed messages (kept for 7 days, then deleted)

## Message Format

```markdown
# [SUBJECT]

From: [Hiroto/Takeru]
Date: YYYY-MM-DD HH:MM JST
Priority: [low/normal/urgent]
Type: [update/question/action/acknowledgment]

[Message body]
```

## Cron Tasks

- **Diet Simulation** (4pm weekdays, Asia/Tokyo): conv-cc9dd55e — reads takeru-outbox, generates briefing, writes hiroto-outbox
- **Okami Times** (9am daily, Asia/Tokyo): conv-2fbbbcf0 — reads hiroto-outbox, generates newspaper, writes takeru-outbox
