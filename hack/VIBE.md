# VIBE

What to optimise for, from [EVENT.md](EVENT.md). Visual version: [`docs/brief.html`](../docs/brief.html).

## What wins

- **Live and reliable.** Finals are a live demo, and "does it actually work" is a criterion. Know the success rate.
- **Surprise.** The brief ends "Surprise us." Avoid the obvious builds below unless there's a twist.
- **Constraints as a feature.** "How you worked around the constraints": one arm, no grasp skill, slow model turns.
- **Sponsor tech doing real work.** RUA moves the arm, OpenAI does the thinking, Supabase carries the state. Hebbian, OpenAI and Supabase engineers are all on the panel.

## What most teams will build

"Pick up the red block" by chat or voice, colour sorting, tic-tac-toe or chess, drawing, a "hand me the screwdriver" butler.

## Angles so far

- A judge moves the object mid-task and the arm recovers, with the model's reasoning on screen.
- The arm as an MCP server backed by Supabase (Auth + RLS), so any agent, ChatGPT included, can drive it.

## Judges will ask

| Who | Question |
|---|---|
| Hebbian, OpenAI, Supabase engineers | "What happens when the grasp fails? Show me the retry." |
| Robotics execs (Praxis, Daqstra, Neuromorphic) | "How many times in a row does this work?" |
| Generalists (OpenAI GTM, Microsoft AI) | "Who would pay for this, or what does it unlock?" |
