<p align="center">
  <img src="assets/jibnip.svg" width="768" alt="Jibnip, a yellow robot arm with one big eye, picks up a teal cube, sets it on a pad, then says something. A different quip every cycle, eight in all.">
</p>

# physical-ai-hack

> “I think, therefore I pick.” — Jibnip

Our build for a one-day Physical AI hackathon. An OpenAI-powered agent gets a goal and drives an SO-101 robot arm through [Hebbian's RUA SDK](https://github.com/Hebbian-Robotics/rua).

**Status:** ideation. Nothing is built yet.

## Repo map

| Path | What |
|---|---|
| [`hack/EVENT.md`](hack/EVENT.md) | Event facts: rules, deliverables, criteria, prizes |
| [`hack/VIBE.md`](hack/VIBE.md) | What to optimise for, judge personas, angles |
| [`hack/DECISIONS.md`](hack/DECISIONS.md) | Decisions log |
| [`docs/brief.html`](docs/brief.html) | Visual brief: constraints, the control loop, RUA, Supabase, the panel. Download and open it in a browser. |

## Stack (planned)

- **Robot:** SO-101 arm, driven through the RUA SDK
- **Brain:** OpenAI models (required)
- **Backend:** Supabase

## Mascot

Jibnip, a tiny arm very proud of picking up a cube. The banner is drawn by [`tools/mascot_banner.py`](tools/mascot_banner.py): `python3 tools/mascot_banner.py assets/jibnip.svg`.
