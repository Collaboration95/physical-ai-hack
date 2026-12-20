# Realistic demo ideas

Based on hardware measurements from 20 December. The success rates are estimates from that data, not measurements. Deliberate pushing is untested; so far it only happened by accident.

## What the arm is good and bad at

It is a reliable, quick pointer and shover: moves land within about 3 mm in 1–2.5 s, inside a 150–300 mm ring near the tabletop. It is bad at grasping. A pick took about 6 attempts on the one object that ever worked, the re-pick failed 2 of 2, and the gripper cannot feel whether it holds anything. Camera-to-robot calibration is rough, and anything reactive is slow: a vision call plus a move takes about 4 s. So the demo should use moves that tolerate 2 cm of error (wide sweeps, taps, pointing, a tool taped in the gripper) and get its personality from OpenAI and voice. A grasp belongs only where a miss is part of the joke.

## Ten ideas

1. **Sparks Joy.** Put anything on Jibnip's desk and it decides whether the object deserves to stay.
   - **Seen:** The arm leans in to look, pauses, then pushes the object back to you or sweeps it off the edge into a bin.
   - **Risk:** Sweeping an arbitrary object off the edge, about 80%.
   - **Props:** Card paddle, bin, assorted junk.
2. **Honest Claw Machine.** You steer the claw with arrow keys, Jibnip heckles, and the vision judge calls win or miss.
   - **Seen:** An arcade claw drops, lifts and usually misses; WIN or MISS fills the screen.
   - **Risk:** The grab, about 30–40%. A miss is expected, as on a real claw machine.
   - **Props:** Die keychains, a cardboard arcade frame.
3. **Séance.** Ask Jibnip a question and it spells the answer on a Ouija board.
   - **Seen:** A pointer glides from letter to letter while the screen echoes each one.
   - **Risk:** Hitting 25 mm letter cells, about 90%. The board must fit the reach ring.
   - **Props:** Printed arc-shaped board, pointer stick.
4. **Permit Office.** Slide your request under the bureaucrat; it reads it and stamps DENIED.
   - **Seen:** Paper goes in, the arm peers at it, then thumps a stamp down.
   - **Risk:** Enough force for a legible stamp, about 60%. A marker X is the fallback, about 85%.
   - **Props:** Self-inking stamp or fat marker, forms.
5. **Buzzword Bell.** Jibnip listens to our own pitch and dings a hotel bell at every "agentic".
   - **Seen:** The presenter talks, the arm slaps a bell and a counter ticks up.
   - **Risk:** Hitting the plunger, about 90%. Weak with the sound off.
   - **Props:** Desk bell.
6. **Mine.** Reach for the biscuit and Jibnip slides it away from your hand.
   - **Seen:** A hand approaches and the arm shoves the biscuit away.
   - **Risk:** Reacting before the hand arrives, about 60%. Needs local hand tracking, not GPT.
   - **Props:** Biscuits, paddle.
7. **Penalty Shootout.** Jibnip flicks a bottle cap at a goal; your finger is the keeper.
   - **Seen:** Wind-up, flick, the cap slides and the scoreboard updates.
   - **Risk:** A straight 20 cm flick, about 70%.
   - **Props:** Caps, a paper goal.
8. **The Accuser.** Three people each make a claim and Jibnip points at the liar.
   - **Seen:** The arm sweeps across the faces, hesitates and jabs at one.
   - **Risk:** Almost none, about 95%. The verdict is theatre.
   - **Props:** A foam pointing hand.
9. **Shell Game.** You shuffle three cups and Jibnip knocks over the one hiding the die.
   - **Seen:** Shuffle, a pause, then a cup goes flying.
   - **Risk:** Tracking identical cups from a low camera, about 50%. Knocking over all three is the fallback.
   - **Props:** Three cups.
10. **Salt Garden.** Tell Jibnip your worry; it writes it in salt, then rakes it away.
    - **Seen:** A stick draws a word in white salt on a black tray, then wipes it.
    - **Risk:** Holding a constant depth across the tray, about 75%.
    - **Props:** Black tray, salt, a stick.

## Self-critique

- **Sparks Joy** is close to "colour sorting" unless the verdicts are funny. Round objects roll.
- **Honest Claw Machine** has little AI in it: the human steers and the model only comments.
- **Séance** is slow, about 2 s per letter, so answers must stay under six letters.
- **Permit Office** depends on a force test we have not done.
- **Buzzword Bell** and **The Accuser** are stage moments, not projects.
- **Mine** and **Shell Game** need speed and tracking, which this setup lacks.
- **Salt Garden** is pretty but not funny.

## Top three

1. **Sparks Joy.** It uses the most forgiving move, a judge can take part with their own object, and "one arm, no grasp" becomes the point.
2. **Honest Claw Machine.** It answers "what happens when the grasp fails?" with the grasp judge we already built.
3. **Séance.** The most reliable of the ten: pure pointing and a strong persona.

## Ten-minute test for Sparks Joy

Tape a 6 cm card paddle to the closed gripper and put a bin at the mount's edge. Place five objects (die keychain, pin box, Jenga block, bottle cap, marker) at three spots each on the A4 sheet. Take each position from the overhead camera, start the paddle 4 cm behind the object, and sweep at the lowest reachable height to the edge.

Count how many of the 15 land in the bin. Twelve or more means build it. Fewer than nine means fall back to Séance.
