# Constraint Poem & Colour Lab (FGCT6020)

Streamlit app that tests how reliably a generative model (Gemini) obeys creative
constraints, and whether the colour palette it produces from a poem matches the
poem's emotional tone.

- **Live App:**
https://constraint-poem-colour-lab-jvhqdacdpezgcqcv8ttxej.streamlit.app/
- **Repository:** https://github.com/rijankarki12/CONSTRAINT-POEM-COLOUR-LAB

## Run
    pip install -r requirements.txt
    export GEMINI_API_KEY=your_key      # or add it to .streamlit/secrets.toml
    streamlit run app.py

Optional environment variables:
- `GEMINI_MODELS="model-a,model-b"` overrides the default primary/fallback models
  (`gemini-3.5-flash-lite`, `gemini-3.5-flash`).
- `VAD_LEXICON_PATH=/path/NRC-VAD-Lexicon.txt` uses the NRC VAD lexicon (Mohammad, 2018)
  instead of the small built-in affect lexicon.

Never commit your API key.

## Test
    pytest

## Structure
- `app.py`: Streamlit interface, API calls, single run, experiment lab
- `analysis.py`: constraint checkers and colour metrics
- `affect.py`: poem valence/arousal, poem-palette alignment, rule-based palette baseline
- `test_analysis.py`, `test_affect.py`: unit tests

## Method
1. Single run: one poem + palette; optional control that differs only in having no constraint.
2. Experiment lab: repeated runs across temperatures. Outputs pass rate, scores,
   palette metrics, poem affect, alignment, latency, plus a CSV for analysis.
3. Hypotheses: H1 palette brightness tracks poem valence; H2 palette saturation tracks
   poem arousal. A rule-based palette (no AI) is shown as a symbolic baseline.
4. Limitations: syllable counts are heuristic; the built-in lexicon is small and not
   validated; checks measure rule-following, not artistic quality.
   
