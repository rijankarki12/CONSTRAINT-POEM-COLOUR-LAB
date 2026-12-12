"""Run with:  pytest test_affect.py"""
import os
import tempfile

from affect import (
    alignment, load_nrc_vad, poem_affect, rule_based_palette,
)
from analysis import clean_hex, palette_metrics


def test_positive_poem_has_high_valence():
    assert poem_affect("bright warm gold sun")["valence"] > 0.7


def test_negative_poem_has_low_valence():
    assert poem_affect("empty grey cold rain")["valence"] < 0.4


def test_stemming_matches_inflections():
    assert poem_affect("fading glowing")["coverage"] == 1.0


def test_no_matches_gives_neutral_and_zero_coverage():
    a = poem_affect("xyzzy qqq")
    assert a["valence"] == 0.5 and a["arousal"] == 0.5 and a["coverage"] == 0.0


def test_storm_is_more_aroused_than_calm():
    assert poem_affect("storm thunder")["arousal"] > poem_affect("calm quiet")["arousal"]


def test_rule_based_palette_is_valid_and_tracks_valence():
    low, high = rule_based_palette(0.1, 0.5), rule_based_palette(0.9, 0.5)
    assert len(low) == 4 and all(clean_hex(c) == c for c in low + high)
    assert palette_metrics(high)["brightness"] > palette_metrics(low)["brightness"]


def test_rule_based_saturation_tracks_arousal():
    calm, intense = rule_based_palette(0.5, 0.1), rule_based_palette(0.5, 0.9)
    assert palette_metrics(intense)["saturation"] > palette_metrics(calm)["saturation"]


def test_alignment_range():
    a = {"valence": 0.5, "arousal": 0.5}
    m = {"brightness": 0.5, "saturation": 0.5}
    assert alignment(a, m) == 1.0
    assert 0.0 <= alignment({"valence": 0.0, "arousal": 0.0}, {"brightness": 1, "saturation": 1}) <= 1.0


def test_load_nrc_vad_format():
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as fh:
        fh.write("Word\tValence\tArousal\tDominance\nhappy\t0.9\t0.6\t0.7\ngrey\t0.3\t0.2\t0.4\n")
        path = fh.name
    try:
        lex = load_nrc_vad(path)
    finally:
        os.remove(path)
    assert lex == {"happy": (0.9, 0.6), "grey": (0.3, 0.2)}
