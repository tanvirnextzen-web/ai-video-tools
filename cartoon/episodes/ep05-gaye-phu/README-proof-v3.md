# Proof 8s v3 — mouth black ring fix

Tanvir spotted a black ring/shadow around the mouth in proof v2.
Root cause: v2 erased the baked mouth per frame with a Gaussian-blurred
RGBA ellipse whose transparent surround was (0,0,0,0) — the blur mixed
black RGB into the semi-transparent edge (dark ring), and its flat patch
colour was lighter than Arif's skin (visible oval/arc).

Fix: no per-frame patch at all. Each pose sprite is made mouthless once
at load by harmonic (Laplace-diffusion) inpainting of the baked mouth,
seeded from a quadratic colour field fitted to sampled skin/fur in an
annulus around the mouth; boundary pixels stay fixed so tone/gradient
continue seamlessly. The S2 viseme kit is composited on the clean
mouthless face. Everything else identical to proof v2.

Outputs: proof-8s-v3.mp4 (720x1280, 24fps, 8.0s, voice+SFX/BGM),
proof-v3-mouth.jpg, proof-v3-contact.jpg.
Verify: test_proof8s_v3.py ALL PASS (incl. mouthless centre dark px = 0
for all 4 poses). Not posted/pushed.
