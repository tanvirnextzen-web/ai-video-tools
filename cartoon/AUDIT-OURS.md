# animeStudio audit for Puchur Ulta Bujh
- .git/.github/contributor files/author fields removed. LICENSE kept (MIT legal notice).
- Vertical 720x1280 already works. Physics/IK/clips good.
- Bangla voice: use AI Studio WAV + lipsync package (Rhubarb phonetic any language / TTS timestamps); add Bangla syllable viseme mapping like japanese.ts.
- BG: replace simple SVG village with Shimulpara layered SVG plates (sky/hills/houses/trees/ground/FG) parallax scroll tied to camera.
- Locked colors: Arif coral/yellow/navy/blue, Puchu orange/white/pink done; green eyes + chibi proportions + braids/cap need kit art modification (animalHeads/cartoon).
- Cast generated: arif/puchu/bhulu/mitu/rasel .toon.json in demo-arif-puchu/.
- Fast render: CLI --workers n built-in (frame pure function). InstaBox 4 vCPU node22, /data 12G free. Sync source without node_modules (~small), pnpm install there once, render --workers 4, 24fps not 30, crf 20, chunk episodes. VM 1.5 CPU is bottleneck; InstaBox expected ~2.5-4x.
