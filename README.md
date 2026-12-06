# noir-geo-short

A Claude skill and procedural Python/FFmpeg workflow for generating vertical **9:16 (1080×1920)** 2.5D geometric noir animated YouTube Shorts.

Designed for mystery, weird-history, and documentary teaser channels that need consistent visual branding, exact word-level audio sync, and retention-first pacing without manual video editing.

## Visual & Retention Architecture

- **Noir-Geometric Style:** Desaturated monochrome charcoal/slate palette, sharp angular silhouettes, subtle film grain, and stark crimson (`#DC143C`) accents.
- **0.00s Hard Hook:** Zero fade-in at frame 0. Opens directly on the highest-contrast crimson visual, 2–3 word bold on-screen hook, and an impact SFX to reduce swipe-away rate.
- **Tight Pacing (28–35s):** Eliminates chronological exposition; front-loads the central twist and cuts hard to black on the final word.
- **Climax-Woven CTA:** Integrates the Related Video prompt directly into the narrative peak instead of adding a separate outro card.
- **Audio Calibration:** Word-level synchronization via `*_words.json`, ambient/mechanical SFX ducked ~16 dB below voiceover, and broadcast-ready loudness normalization (`-14 LUFS`, `-2 dBFS` true peak).
- **Token-Efficient QA:** Reuses a locked rendering template and validates framing through a single compact JPEG contact sheet.

## Repository Structure

```text
noir-geo-short/
├── SKILL.md                  # Core skill instructions and retention rules
├── README.md                 # Documentation
├── LICENSE                   # MIT License
├── .gitignore                # Excludes media renders, audio, and secrets
├── references/
│   └── style-guide.md        # Palette, typography, and safe-zone layout specs
└── template/                 # Locked 2.5D Python renderer & muxing scripts
    ├── engine.py
    ├── render.py
    ├── mix.py
    ├── finish.sh
    └── make_timestamps.py
