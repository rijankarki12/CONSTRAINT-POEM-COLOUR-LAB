"""Poem affect (valence / arousal), poem-palette alignment and a rule-based
palette baseline for the Constraint Poem & Colour Lab (FGCT6020).

Hypotheses tested in the experiment lab (after Valdez & Mehrabian, 1994;
Russell, 1980):
  H1  palette brightness tracks poem valence (more positive -> brighter)
  H2  palette saturation tracks poem arousal (more intense -> more saturated)

The built-in lexicon is small and hand-rated: it is illustrative, NOT validated.
For serious analysis set the environment variable VAD_LEXICON_PATH to the
NRC VAD lexicon (Mohammad, 2018), which rates about 20,000 English words.
"""
import colorsys
import os
import re
from functools import lru_cache
from statistics import mean

# word -> (valence, arousal), both 0..1 (0.5 = neutral / medium)
BUILTIN_LEXICON = {
    # low valence, low-to-medium arousal
    "rain": (0.40, 0.30), "grey": (0.30, 0.25), "gray": (0.30, 0.25),
    "cold": (0.30, 0.40), "empty": (0.20, 0.25), "quiet": (0.55, 0.15),
    "still": (0.50, 0.10), "slow": (0.45, 0.15), "late": (0.35, 0.45),
    "wait": (0.40, 0.30), "dark": (0.30, 0.40), "night": (0.40, 0.25),
    "shadow": (0.30, 0.30), "fog": (0.35, 0.20), "damp": (0.30, 0.25),
    "wet": (0.40, 0.35), "lonely": (0.15, 0.30), "sad": (0.12, 0.30),
    "grief": (0.08, 0.45), "tired": (0.25, 0.15), "weary": (0.25, 0.15),
    "silence": (0.45, 0.10), "silent": (0.45, 0.10), "fade": (0.30, 0.20),
    "gone": (0.20, 0.30), "lost": (0.18, 0.40), "ache": (0.15, 0.45),
    "heavy": (0.25, 0.30), "rust": (0.30, 0.25), "concrete": (0.40, 0.30),
    "steel": (0.40, 0.35), "bench": (0.50, 0.15), "platform": (0.45, 0.30),
    "train": (0.50, 0.50), "rail": (0.45, 0.40), "puddle": (0.40, 0.20),
    "mist": (0.45, 0.20), "ash": (0.25, 0.20), "bare": (0.30, 0.25),
    "pale": (0.35, 0.20), "winter": (0.35, 0.25), "tear": (0.15, 0.45),
    "alone": (0.20, 0.30), "pause": (0.45, 0.15), "dusk": (0.45, 0.20),
    # high valence
    "light": (0.80, 0.45), "bright": (0.85, 0.60), "warm": (0.80, 0.35),
    "gold": (0.80, 0.50), "golden": (0.82, 0.50), "sun": (0.88, 0.55),
    "sunlight": (0.88, 0.50), "dawn": (0.75, 0.40), "morning": (0.75, 0.40),
    "bloom": (0.85, 0.50), "flower": (0.85, 0.40), "green": (0.70, 0.35),
    "laugh": (0.90, 0.65), "laughter": (0.90, 0.65), "joy": (0.95, 0.70),
    "happy": (0.92, 0.60), "love": (0.93, 0.65), "hope": (0.80, 0.45),
    "home": (0.80, 0.30), "gentle": (0.75, 0.20), "soft": (0.70, 0.20),
    "sweet": (0.85, 0.40), "music": (0.80, 0.55), "dance": (0.85, 0.75),
    "spring": (0.80, 0.50), "sky": (0.65, 0.30), "glow": (0.80, 0.45),
    "kind": (0.80, 0.30), "calm": (0.75, 0.10), "peace": (0.85, 0.10),
    "smile": (0.90, 0.50), "tender": (0.78, 0.30), "breeze": (0.70, 0.30),
    "lantern": (0.70, 0.35), "amber": (0.70, 0.35), "cosy": (0.82, 0.15),
    # high arousal
    "storm": (0.25, 0.85), "thunder": (0.30, 0.85), "fire": (0.45, 0.85),
    "burn": (0.30, 0.85), "rush": (0.50, 0.85), "run": (0.55, 0.75),
    "race": (0.55, 0.80), "scream": (0.10, 0.95), "crash": (0.20, 0.90),
    "lightning": (0.40, 0.90), "roar": (0.30, 0.90), "blaze": (0.50, 0.90),
    "wild": (0.55, 0.80), "flash": (0.55, 0.80), "shatter": (0.15, 0.85),
    "panic": (0.08, 0.95), "fear": (0.10, 0.85), "angry": (0.10, 0.88),
    "rage": (0.08, 0.92), "sprint": (0.55, 0.85), "slam": (0.25, 0.85),
}

NEUTRAL = {"valence": 0.5, "arousal": 0.5, "coverage": 0.0}
COOL_RGB = (43, 74, 111)    # low valence anchor (muted blue)
WARM_RGB = (232, 163, 61)   # high valence anchor (amber)


def load_nrc_vad(path):
    """Parse the NRC VAD lexicon (tab-separated: word, valence, arousal, dominance)."""
    lex = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3:
                continue
            try:
                lex[parts[0].lower()] = (float(parts[1]), float(parts[2]))
            except ValueError:
                continue  # header or malformed line
    return lex


@lru_cache(maxsize=1)
def get_lexicon():
    path = os.environ.get("VAD_LEXICON_PATH")
    if path and os.path.exists(path):
        lex = load_nrc_vad(path)
        if lex:
            return lex
    return BUILTIN_LEXICON


def lexicon_source():
    lex = get_lexicon()
    return "built-in (small, illustrative)" if lex is BUILTIN_LEXICON else f"NRC VAD ({len(lex):,} words)"


def _lookup(word, lex):
    stems = [word]
    for suffix in ("ing", "ed", "es", "s", "ly"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            stems.append(word[: -len(suffix)])
    for stem in stems:
        for cand in (stem, stem + "e"):
            if cand in lex:
                return lex[cand]
    return None


def poem_affect(poem, lexicon=None):
    """Mean valence / arousal of the poem's rated words, plus lexicon coverage."""
    lex = lexicon if lexicon is not None else get_lexicon()
    tokens = re.findall(r"[a-z']+", poem.lower())
    hits = [h for h in (_lookup(t, lex) for t in tokens) if h]
    if not hits:
        return dict(NEUTRAL)
    return {
        "valence": mean(v for v, _ in hits),
        "arousal": mean(a for _, a in hits),
        "coverage": len(hits) / max(len(tokens), 1),
    }


def alignment(affect, metrics):
    """0..1 agreement between poem affect and palette (H1: valence~brightness, H2: arousal~saturation)."""
    d_v = abs(affect["valence"] - metrics["brightness"])
    d_a = abs(affect["arousal"] - metrics["saturation"])
    return max(0.0, 1 - (d_v + d_a) / 2)


def rule_based_palette(valence, arousal):
    """Symbolic baseline: cool->warm hue by valence, saturation by arousal, no AI."""
    base = [c + (w - c) * valence for c, w in zip(COOL_RGB, WARM_RGB)]
    hue, _, _ = colorsys.rgb_to_hsv(*(x / 255 for x in base))
    sat = min(max(0.25 + 0.70 * arousal, 0.0), 1.0)
    val0 = 0.35 + 0.55 * valence
    palette = []
    for d_hue, d_val in [(-0.02, -0.20), (-0.01, -0.07), (0.01, 0.07), (0.02, 0.20)]:
        r, g, b = colorsys.hsv_to_rgb(
            (hue + d_hue) % 1.0, sat, min(max(val0 + d_val, 0.05), 1.0)
        )
        palette.append("#%02X%02X%02X" % (round(r * 255), round(g * 255), round(b * 255)))
    return palette
