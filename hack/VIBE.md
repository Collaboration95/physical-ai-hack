# VIBE

Judgement, built from [EVENT.md](EVENT.md). The visual version is in [`docs/brief.html`](../docs/brief.html).

## Axes (0–5)

| Axis | Score | Signal |
|---|---|---|
| wow | 4 | Criteria include "Style: was the room impressed" and "X Factor". The finals are live on stage. The brief ends "Surprise us." |
| part | 1 | A closed panel judges. No audience vote. |
| sponsor | 5 | RUA SDK and OpenAI models are both mandatory. Engineers from OpenAI, Hebbian and Supabase are on the panel. |
| util | 2 | No problem statement. Robotics operators (Praxis, Daqstra) on the panel give it a little weight. |
| rigor | 3 | "Reliability: does it actually work" is a criterion. The panel is technical, but no measurements are required. |
| hire | 2 | Prizes are credits only. The host is YC-backed and robotics founders judge, so this is a soft signal at most. |
| craft | 3 | "Style" is a criterion, and the deliverables include a 1-minute video and social posts. |
| theme | 3 | Robot Use Agents are the theme, and "worked around the constraints" is a criterion. |

## Derived settings

`fun` = 5, `cred` = 5.

| Setting | Value |
|---|---|
| Screens | Hero interaction + result |
| Demo format | You drive a live walkthrough |
| Quips | allowed in-world (characters may speak; UI copy stays plain) |
| Visual check stresses | Motion over time, scale, legible at 5 m |
| Sponsor tech | Essential at runtime and visible on screen |
| UI directions | Push metaphor and motion apart |
| Lens order | D1 impeccable, D2 frontend-design, D3 hallmark, D4 gstack |
| Pitch spine | The moment → who made it → how the tech makes it possible |
| Tagline mode | Credible + specific: names the user, the result and a number |
| Risk posture | Live walkthrough with a recorded backup |
| Judge personas | Sponsor engineer, domain lead, generalist |

## Angles

- **Coolest version:** the arm finishes a physical task live, and keeps going when a judge moves the object halfway through. The model's reasoning is on screen as it recovers.
- **Who says "whoa", and when:** the robotics founders (Praxis, Daqstra, Neuromorphic) at the moment of recovery, since that's the part they know is hard. The OpenAI engineers when they see the plan → act → verify loop.
- **What most teams will build:** "pick up the red block" by chat or voice, colour sorting, tic-tac-toe or chess, drawing, a "hand me the screwdriver" butler. Avoid these unless there's a twist.
- **Non-obvious sponsor use:** make the arm an MCP server backed by Supabase, so any agent (ChatGPT itself, not only our loop) can drive it with per-user RLS. Or use GPT-6.3 Astra's `video_read` to grade each attempt from video before the agent declares success.

## Prize stack

One track only. Each place comes with OpenAI credits, Supabase credits and ChatGPT Pro together, so there is no separate prize to chase.

| Prize | Same build? | What it needs on top |
|---|---|---|
| Finals (top 5) | Yes | A submission that passes the format check, and a demo that works when the top 5 are picked |
| 1st–3rd | Yes | A 3-minute live demo that holds up on stage, plus 2 minutes of Q&A on how it works |

## Judge personas

| Persona | Named on panel | Cares about | Will ask |
|---|---|---|---|
| Sponsor engineer | Hebbian MTS ×2, OpenAI engineer / FDE, Supabase SWE | Whether the SDK, models and platform are used properly rather than bolted on | "What happens when the grasp fails? Show me the retry." |
| Domain lead | Praxis Robotics, Daqstra, Neuromorphic execs | Reliability, real-world transfer, what's hard about it | "How many times in a row does this work?" |
| Generalist | OpenAI Deployment Co. GTM, Microsoft AI MTS | The story and the moment | "Who would pay for this, or what does it unlock?" |

## Optimise for

A live arm moment that works first time on stage, with OpenAI visibly doing the thinking, RUA doing the moving, and Supabase visibly carrying the state.
