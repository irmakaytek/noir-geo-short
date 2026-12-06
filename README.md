# noir-geo-short

A Claude skill and procedural Python/FFmpeg workflow for generating vertical **9:16 (1080×1920)** 2.5D geometric noir animated YouTube Shorts.

Designed for mystery, weird-history, and documentary teaser channels that need consistent visual branding, exact word-level audio sync, and retention-first pacing without manual video editing.

<!-- Önizleme eklemek için assets/preview.png dosyasını ekleyip aşağıdaki satırı aç -->
<!-- ![Preview](assets/preview.png) -->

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
```

## Requirements

- **Python** 3.10+
- **FFmpeg** & **FFprobe** available in system `PATH`
- **Claude Desktop** or **Claude Code CLI**
- Voiceover audio (`.mp3`) + aligned word timestamps (`_words.json`)

## Installation

### Claude Code CLI
Clone the repository into your local skills directory:

```bash
git clone [https://github.com/KULLANICI_ADIN/noir-geo-short.git](https://github.com/KULLANICI_ADIN/noir-geo-short.git) ~/.claude/skills/noir-geo-short
```

### Claude Desktop
1. Download or zip this repository (excluding large media files).
2. Import `SKILL.md` (and `references/`) into your Claude Desktop Skills or Project knowledge.

## Quick Usage

1. Generate word-level timestamps from your voiceover and script:
   ```bash
   python template/make_timestamps.py voiceover.mp3 --script script.txt --out short_words.json
   ```
2. Invoke Claude with the `noir-geo-short` skill, providing `voiceover.mp3` and `short_words.json`.
3. Claude writes only the shot sequence (`story.py`) and sound cues (`audio.py`), renders via `finish.sh`, and outputs the final vertical MP4.

## Output Specifications

| Parameter | Value |
| :--- | :--- |
| Resolution | `1080×1920` (9:16 vertical) |
| Frame Rate | `24 fps` |
| Video Codec | `H.264` (~8–10 Mbps) |
| Audio | `AAC 320 kbps`, normalized to `-14 LUFS` |

## License

MIT License — see [LICENSE](LICENSE) for details.
