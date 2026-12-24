"""Bangla text -> mouth cues (Preston Blair letters, as the rigs' viseme controls map them).

The rigs' `viseme` controls take the letters A-H and X:
    A closed (m b p)   B slight (most consonants, i)   C open (e)   D wide (a)
    E round (o, the inherent vowel)   F puckered (u)   G teeth on lip (f v)   H tongue (l)   X rest

`tokens(text)` splits Bangla into (letter, weight) per sound: a consonant onset, then its vowel
(the sign after it, or the inherent vowel, which Bangla drops at the end of a word). Punctuation
gives a pause.

`cues(text, duration, intervals=None)` spreads the tokens over the line by weight. If `intervals`
is given, they are warped onto those speech intervals, so silences in the audio stay closed. Every
cue holds at least `hold` s (2 frames at 24 fps), and the line ends on X.

With `energy` (the voice's loudness envelope, [(t, 0..1)] line-relative, 1 = the line's loudest), the
mouth follows the voice: a vowel the voice says softly (under `soft`) opens only slightly (B), and
under `quiet` the mouth rests (X).
"""

VOWEL_SIGN = {"া": "D", "ি": "B", "ী": "B", "ু": "F", "ূ": "F", "ৃ": "B", "ে": "C", "ৈ": "C", "ো": "E", "ৌ": "E"}
VOWEL = {"অ": "E", "আ": "D", "ই": "B", "ঈ": "B", "উ": "F", "ঊ": "F", "ঋ": "B", "এ": "C", "ঐ": "C", "ও": "E", "ঔ": "E"}
LABIAL = set("পফবভম")
TONGUE = set("লর")
TEETH = set()                     # Bangla has no f/v; ফ/ভ are aspirated stops, closed lips
HASANTA, NUKTA = "\u09cd", "\u09bc"
MARKS = {"ং": "B", "ঃ": None, "ঁ": None}
PAUSE = {"।": 0.7, ",": 0.5, "!": 0.4, "?": 0.4, ".": 0.5, "…": 0.8, "-": 0.3}
W_VOWEL, W_ONSET, W_CODA = 1.0, 0.35, 0.4


def _consonant(ch):
    return ("\u0995" <= ch <= "\u09b9") or ch in "ড়ঢ়য়ৎ"


def tokens(text):
    """[(letter, weight)]; a pause is ('X', weight)."""
    out = []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if ch in PAUSE:
            if ch == "." and text[i:i + 3] == "...":
                out.append(("X", PAUSE["…"])); i += 3; continue
            out.append(("X", PAUSE[ch])); i += 1; continue
        if ch.isspace():
            out.append(("_", 0.0)); i += 1; continue
        if ch in VOWEL:
            out.append((VOWEL[ch], W_VOWEL)); i += 1; continue
        if ch in MARKS:
            if MARKS[ch]:
                out.append((MARKS[ch], W_CODA))
            i += 1; continue
        if _consonant(ch):
            # a cluster: consonant (+ nukta) (+ hasanta + consonant)...
            cluster = [ch]; i += 1
            while i < n and text[i] == NUKTA:
                i += 1
            while i + 1 < n and text[i] == HASANTA and _consonant(text[i + 1]):
                cluster.append(text[i + 1]); i += 2
                while i < n and text[i] == NUKTA:
                    i += 1
            first = cluster[0]
            onset = "A" if first in LABIAL else "H" if first in TONGUE else "B"
            if i < n and text[i] == HASANTA:          # a dead consonant (hasanta at word end)
                out.append((onset, W_CODA)); i += 1; continue
            if i < n and text[i] in VOWEL_SIGN:
                out.append((onset, W_ONSET)); out.append((VOWEL_SIGN[text[i]], W_VOWEL)); i += 1
                continue
            # the inherent vowel: dropped at the end of a word, else a round 'o'
            end = i >= n or text[i].isspace() or text[i] in PAUSE
            if end:
                out.append((onset, W_CODA))
            else:
                out.append((onset, W_ONSET)); out.append(("E", 0.8))
            continue
        i += 1                                         # anything else (latin, digits, ZWJ): skip
    # spaces only separate words; drop them
    return [(v, w) for v, w in out if v != "_"]


def cues(text, duration, intervals=None, hold=2 / 24, start=0.0, energy=None, soft=0.3, quiet=0.06):
    """Mouth cues [{start, end, value}] for `text` over `duration` s from `start` (line-relative),
    optionally warped onto speech `intervals` [(a, b)] (line-relative seconds)."""
    toks = tokens(text)
    # pauses at the very end are the line's tail, not speech
    while toks and toks[-1][0] == "X":
        toks.pop()
    if not toks:
        return [{"start": start, "end": round(start + duration, 3), "value": "X"}]
    if not intervals:
        intervals = [(start, start + duration)]
    total_w = sum(w for _, w in toks)
    total_t = sum(b - a for a, b in intervals)

    def warp(frac, start=False):
        # a sound starting where an interval ends starts at the next one (not across the silence)
        target = frac * total_t
        for a, b in intervals:
            if target < b - a - 1e-9 or (not start and target <= b - a + 1e-9):
                return a + target
            target -= b - a
        return intervals[-1][1]

    ev, cum = [], 0.0
    for v, w in toks:
        ev.append([warp(cum / total_w, start=True), warp((cum + w) / total_w), v])
        cum += w
    # silences between the intervals are closed mouths
    for (a0, b0), (a1, b1) in zip(intervals, intervals[1:]):
        if a1 - b0 > 0.06:
            ev.append([b0, a1, "X"])
    ev.sort()
    if energy:
        ts = [t for t, _ in energy]
        import bisect

        def level(a, b):
            i, j = bisect.bisect_left(ts, a), bisect.bisect_right(ts, b)
            vals = [v for _, v in energy[i:j]] or [energy[min(i, len(energy) - 1)][1]]
            return sum(vals) / len(vals)
        for e in ev:
            lv = level(e[0], e[1])
            if lv < quiet:
                e[2] = "X"
            elif lv < soft and e[2] in "CDE":
                e[2] = "B"
    # merge runs of one letter; fold cues shorter than `hold` into their neighbour
    merged = []
    for a, b, v in ev:
        if merged and (merged[-1][2] == v or b - a < hold) and not (v == "A" and merged[-1][2] != "A"):
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b, v])
    out = []
    for a, b, v in merged:
        if b - a < hold:                               # a closed-lip cue that stayed short: lengthen
            b = a + hold
        if out and a < out[-1]["end"]:
            a = out[-1]["end"]
        if b - a <= 0:
            continue
        out.append({"start": round(a, 3), "end": round(b, 3), "value": v})
    end = out[-1]["end"]
    out.append({"start": end, "end": round(end + 0.12, 3), "value": "X"})
    return out
