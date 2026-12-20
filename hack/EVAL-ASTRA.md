# Keep the SO-101. Change the demo.

**Spend the two hours knocking down five hand-set dominoes.** I wouldn’t promise 80% for any grasp today. The brief reports one stand in five and zero stacks in one attempt. [Bench notes](../docs/arm.md#coloured-blocks--real-arm-20-december-late) say one in four but describe five outcomes. Neither sample establishes a reliable gap against the reported 57% and 18% simulations.

## Causes, ranked

1. **Our scripts can proceed without a valid grasp pose.** [Die control](../tools/servo.py#L39-L56) falls through to descent after a failed correction. [Block control](../tools/blk2.py#L46-L62) returns coordinates when iterations expire. Both can close after failed descent. In `.arm-local/pick/moves.jsonl` lines 80–81, descent failed and the jaws closed at reported z=+17.5 mm. Line 260 marked −12 mm “reached” at −4.5 mm. RUA estimates tool position from encoders. No independent measurement confirms fingertip position.
2. **The visual target is unreliable at contact.** A Jacobian measured at z≈27–30 mm gets reused at 20 mm. Exposure clips yellow, the detector crops the image at row 420, and the last 32 mm lack visual correction. In `grn-low-wrist.jpg` the finger overlaps the block edge. In `die4-closed-wrist.jpg` the jaws surround the clasp.
3. **The lift ignores pivot geometry and exceeds reach.** [Stand](../tools/blk2.py#L88-L101) tracks a visible centroid, never locates the far pivot and swings along world X regardless of block yaw. Two of four logged arc lifts hit joint limits (272, 308), as did stack lift and carry (198–199). Green stayed flat even with opening 0.288 through a completed lift (287–288).

## Would hardware help?

A [UR5e](https://www.universal-robots.com/manuals/EN/HTML/SW10_7/Content/prod-usr-man/complianceUR5e/H_g5_sections/appendix_g5/tech_spec_sheet.htm) offers 850 mm reach and ±0.03 mm pose repeatability. It could remove those reach failures and still repeatedly grab the clasp. The soft fingers can read 0.004 full or empty on the pin box (bench notes, line 80). Stiffer parallel jaws with thin friction pads should reduce TPU flattening and improve width sensing. Neither upgrade has a defensible percentage gain here.

## What others do

[River’s SO-101 Jenga setup](https://river.berlin/blog/so101-aruco/) registers ArUco-tagged blocks against a calibration board. [Fireloop](https://www.fireloop.ai/blog/hand-eye-calibration/) calibrates wrist optics and camera-to-gripper geometry across poses. The [LeRobot ACT route](https://huggingface.co/blog/sherryxychen/train-act-on-so-101) needs consistent camera placement and joint calibration. A [physical SO-101 benchmark](https://arxiv.org/html/2606.08881v1) used 100 teleoperated demonstrations per task. ACT scored 75% on pen transfer and 0% on color sorting.

## Two-hour plan

1. **20 min** — Mark five reset positions near 210 mm radius. Clear cables and neighboring blocks. Have a human reset between trials.
2. **40 min** — Preview one short sideways tap on the first block’s upper half. Verify clearance from fresh views and controller feedback. Check the active guard before testing. The local profile says −35 mm, notes say −100 mm, and fingertip contact occurred near tool z=−20 mm. Reject limited poses and stop on discrepancies.
3. **60 min** — Freeze setup and film 20 resets overhead. Score success only if all five fall from one tap. Count aborts as failures. Require ≥17/20 for the demo. Report the count. The [98.7% result](../docs/arm.md#speed-reach-and-jenga--20-december-afternoon) was simulation only.
