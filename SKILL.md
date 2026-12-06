---
name: noir-geo-short
description: Build vertical (9:16, 1080x1920, 24 fps) 2.5D geometric noir animated YouTube Shorts using a monochrome charcoal and crimson Python/FFmpeg rendering pipeline. Trigger when creating mystery, weird-history, or documentary teaser Shorts with word-level audio sync (_words.json), 0.00s zero fade-in hooks, 28-35s tight pacing, and climax-woven CTAs.
---

# noir-geo-short

Generate retention-optimized vertical (9:16) 2.5D geometric noir animated YouTube Shorts using the locked Python/FFmpeg rendering pipeline.

## 1. Output Specifications

- **Resolution:** `1080x1920` (9:16 vertical)
- **Frame Rate:** `24 fps`
- **Video:** `H.264`, ~8–10 Mbps
- **Audio:** `AAC 320 kbps`, normalized to `-14 LUFS`, true peak cap `-2.0 dBFS`
- **Target Duration:** `28–35 seconds` (strictly under 40 seconds)

## 2. Retention & Pacing Rules (Mandatory)

1. **0.00s Zero Fade-In Hook:**
   - Never fade in from black at frame 0.
   - Open at `0.00s` on the highest-contrast crimson-and-monochrome hero visual, paired with a bold 2–3 word on-screen hook (e.g., `DOES NOT EXIST`, `NUCLEAR TRIGGER?`) and an immediate audio impact hit.
2. **Front-Load the Impossible Twist:**
   - Eliminate slow chronological setup (never open with "In 1954..." or "If you tune a radio...").
   - Deliver the central mystery or impossible contradiction in the first 2 seconds.
3. **Climax-Woven CTA (No Separate Outro):**
   - Never wind down the story to pitch a linked video.
   - Weave the Related Video prompt directly into the final climactic reveal, with a subtle downward crimson indicator pointing toward the YouTube Shorts Related Video link area.
4. **Hard Cut Ending:**
   - Cut cleanly to black on the final spoken word (or max 0.3s reverb tail). Do not append a separate disclaimer or slow fade-out card.

## 3. Visual Architecture

- Follow the exact palette, typography, and mobile safe-zone margins defined in `references/style-guide.md`.
- Keep all key faces, stamps, and captions inside the YouTube Shorts safe zone so the right-side action buttons and bottom title/CTA overlay never obscure text.
- Use stark crimson (`#DC143C`) sparingly as the sole focal accent against desaturated charcoal/slate silhouettes and subtle film grain.

## 4. Audio & Synchronization

- Lock every shot transition, stamp slam, and silence drop directly to exact timestamps from `*_words.json`.
- Calibrate continuous mechanical or ambient SFX (buzz, static, rain, hum) **14–16 dB below the voiceover** so narration stays crystal clear on mobile speakers.
- Use brief true dead-air silence drops (0.8–1.5s) on narrative shock beats to create contrast before the sound bed returns.

## 5. Token-Efficient Execution Workflow

1. **Reuse Locked Assets:** Start from `template/` (or the provided project source zip). Keep the core renderer (`engine.py`, `render.py`, `mix.py`, `finish.sh`) untouched.
2. **Minimal Edits:** Rewrite only `story.py` (shot list and 9:16 camera framing) and `audio.py` (SFX and mix cues), plus any minimal timing parameter if required.
3. **No Installations:** Do not install third-party Python or system packages unless explicitly requested.
4. **Single Contact-Sheet QA:** Render and inspect **only one** compact JPEG contact sheet (key frames across all beats) to catch text clipping, overlaps, or safe-zone violations. Fix all issues in one pass, then run `finish.sh` to encode the final MP4.
