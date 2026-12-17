# Ep05 গায়ে ফুঁ দিলো পুচু?! (visual+SFX cut, voice pending)
- Script: ../next-story/SCRIPT-A-GAYE-PHU.md | 54.0s, 720x1280, 24fps, h264+aac
- Render: `python3 render_ep05.py && ./mix-audio.sh` (PIL compositor, local)
- Assets: locked expressions (arif/puchu), bg-uthan-new, branding/logo.webp (circular-masked),
  prop-kolshi-basket; drawn flat props where no library asset exists (mango/branch/hand fan/
  table fan/banana leaf/wind) — branch leaves read flatter than painted bg (known flaw).
- Subtitles: Bangla karaoke, Noto Sans Bengali Bold + raqm shaping, word highlight, speaker chip.
- Audio: BGM happy-ukulele + birds + whoosh/pop/boing/bonk/slide-whistle/munch/bell (assets-library/sfx).
  NO VOICE — no browser/TTS available in this run; dialogue is subtitle-only. Mux voice lines
  (Puchu=Zephyr, Arif=Puck per locked voices) onto video-only.mp4 when available, timings in LINES.
- Hidden paw: mango-leaf paw print ground-left from 44s + outro.
- Avoided puchu-shocked (half-cut in source) and arif-happy (ground-patch ghost box).
