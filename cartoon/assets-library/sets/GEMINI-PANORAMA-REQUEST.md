# Panorama sets: what to ask Gemini for

Written for: Gemini image generation, in Tanvir's Gemini chat. Paste the MASTER message once, then
one location at a time. Attach the files named under each location. Nothing from here is used until
Tanvir locks it.

Why: the camera now pans and trucks across a set (tools/staging). On a background only as wide as the
frame every shot shows the same picture. A panorama about three frames wide shows a different part
of the place in each shot, and its layers move at different speeds (parallax), so the place feels
alive.

What we need per location (all 16:9, 1920×1080 each, same style as the locked backgrounds):

1. Three panels that join edge to edge into one panorama: LEFT, CENTRE, RIGHT. For a location that
   has a locked background, that background is the CENTRE, unchanged. Only LEFT and RIGHT are new.
2. A foreground strip: plants, a fence, a post, the edge of a stall, drawn alone on flat magenta
   #FF00FF, to be placed in front of the people.

## MASTER message (send once)

```
You are drawing backgrounds for a Bangla 2D cartoon series set in a village (Shimulpara). I attach
the series' approved backgrounds: match their style exactly. That means the same painterly cartoon
rendering, line weight, palette, soft afternoon light from the upper left, and shadows falling to
the lower right.

Rules for every image I ask for:
- 16:9, 1920x1080. No people, no animals, no text, no logos, no watermark.
- The horizon (eye level) sits at the same height as in the attached background (about 52% down
  the image). The ground is open and walkable across the lower third.
- When I ask for a LEFT or RIGHT panel, it continues the attached CENTRE image past its left or right
  edge. Everything that crosses the shared edge (the ground, the path, the fence, the treeline, the
  sky and its clouds) must line up exactly, at the same height, colour and scale. Treat the CENTRE's
  edge as a seam the viewer must not see.
- Do not redraw or change the attached CENTRE image.
- When I ask for a FOREGROUND strip, draw only those objects, large and close to the camera, on a
  flat pure magenta (#FF00FF) background. No magenta inside the objects, no shadows on the magenta,
  clean edges.
Reply with the image only.
```

## Locations

### 1. Cha dokan (Karim's tea stall)
Attach: `backgrounds/bg-cha-dokan-new.png` (CENTRE, locked).

- LEFT: `Continue this tea stall scene to the LEFT. The village lane carries on past a big tree, a mud-wall hut with a thatched roof, a bamboo fence and banana plants. Keep the same ground, sky and light.`
- RIGHT: `Continue it to the RIGHT. The dirt road bends towards the pond seen in the distance, with bamboo clumps, a coconut palm, a small grocery kiosk with sacks and jars, and a bench under a mango tree.`
- FOREGROUND: `A foreground strip for the tea stall: a low bamboo fence section, a clump of tall grass, a wooden post with a kettle hanging from it, and a banana plant's lower leaves. Each object separate, spread across the image.`

### 2. Uthan (the courtyard)
Attach: `backgrounds/bg-uthan-new.png` (CENTRE, locked).

- LEFT: `Continue this courtyard to the LEFT: the bamboo fence with its gate, a haystack, a clay oven (chula) under a small roof, a guava tree, a rope line with a gamchha and a saree drying.`
- RIGHT: `Continue it to the RIGHT, past the mango tree and the tube-well: a cowshed with a straw roof, a pile of firewood, a jackfruit tree, and the fence turning back towards the house.`
- FOREGROUND: `A foreground strip for the courtyard: marigold pots, a broom leaning on a post, a low bamboo fence section, a big leafy branch from the top-left corner.`

### 3. Pukur par (the pond bank): a new location, no locked art yet
Attach: `backgrounds/bg-uthan-new.png` and `backgrounds/bg-gramer-rasta-new.png` (style only).

- CENTRE: `A village pond bank in the same style: a still green pond in the middle distance, a brick ghat (steps) going down into the water at the centre, coconut palms leaning over the water, lily pads, a small wooden boat tied at the edge. Open grassy ground in the lower third for people to stand on.`
- LEFT and RIGHT: as in the MASTER rules, continuing that CENTRE. LEFT: a bamboo grove and a path coming down to the pond. RIGHT: a banyan tree with a raised platform round its trunk, and fishing nets drying on poles.
- FOREGROUND: `A foreground strip for the pond bank: tall reeds, a clump of kolmi (water spinach) leaves, a fishing rod resting on a forked stick.`

### 4. Rastar mor (the road junction): a new location, no locked art yet
Attach: `backgrounds/bg-gramer-rasta-new.png` (style only).

- CENTRE: `A village road junction in the same style: two dirt roads meet in a wide open crossing in the lower half; a tea-and-betel kiosk on one corner, a big rain tree with a bench round it on another, a signpost with a blank board (no text), electric poles with wires, paddy fields beyond.`
- LEFT and RIGHT: as in the MASTER rules, continuing that CENTRE. LEFT: one road leaving past a small school wall and a pond edge. RIGHT: the other road leaving past a rickshaw stand (no people) and a row of shop shutters.
- FOREGROUND: `A foreground strip for the junction: a bicycle leaning on a post, a pile of bricks, roadside grass and a milestone (blank, no text).`

## When the images come back (agent's checks, before Tanvir's lock)

- Stitch LEFT + CENTRE + RIGHT into one 5760×1080 image. At each seam, the ground line, the horizon
  and the colours must line up within a few px. If a seam shows, ask Gemini again for that panel. Do
  not paint over the seam yourself.
- The CENTRE must be byte-identical to the locked background where one exists.
- Key the foreground strip on #FF00FF into a PNG with alpha. Check the edges at 2x.
- Make a review sheet: the stitched panorama with the seams marked, the locked background above it,
  the foreground strip on grey.
- After Tanvir locks it, it becomes a set (`assets-library/sets/<id>.set.json`):
  - `world: [5760, 1080]`;
  - layers: the panorama at parallax 1 and the foreground strip pieces at parallax 1.2–1.3, z 40;
  - marks measured on the panorama; the floor's horizon at about y 560.
