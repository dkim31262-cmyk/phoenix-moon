# MV pipeline: photos + song -> 60 s vertical music video

Code only. The song, the photos, `lyrics.json` and every render stay **out of this public repo**;
bring them into each new session by upload.

## Layout of the working folder (`MV_DIR`, default `/tmp/mv`)

```
src/song.wav         the song (44.1/48 kHz WAV, extracted from the upload)
src/song_fixed.wav   written by fix_audio.py
src/cover.png        end-card art
lyrics.json          private: lyric lines (t0, t1, th, en), floats, title, meta
kf/m01..m09.png      9:16 crops of the photos (crop_moon.py)
depth/m*.npy         depth maps (depth.py)
plan.json            shot list (make_plan.py)
```

## Steps

| # | Script | What it does |
|---|--------|--------------|
| 1 | `whisper.py` | faster-whisper word timings for the chosen section (used to time lyric lines) |
| 2 | `fix_audio.py` | patches the 0.76 s dead stop at 140.62 s with the same bar from the first chorus, +3.5 dB on the thin bar after it |
| 3 | `crop_moon.py` | crops each photo to 9:16 around a chosen centre (`UPLOADS` = folder of the uploads) |
| 4 | `depth.py` | Depth Anything V2 (ONNX) depth maps for 2.5D parallax |
| 5 | `liveportrait/setup.sh` | downloads the LivePortrait HF space, patches it for CPU + Python 3.13, makes 15 fps driving clips |
| 6 | `liveportrait/batch.sh` | animates every keyframe (head turns, blinks, smiles) -> `anim/<key>--<drv>.mp4` |
| 7 | `make_plan.py` | beat-snapped shot list (129 BPM), camera moves, flashes, confetti, lyric timing |
| 8 | `render.py plan.json out.mp4` | 1080x1920 30 fps render: animated faces (ping-pong, 15->30 fps blend), parallax, glow, Thai captions (Prompt font, RAQM), end card, then muxes `song_fixed.wav` from 102.12 s for 60 s |

Environment variables: `MV_DIR`, `LP_DIR` (LivePortrait folder, default `/tmp/lp/LivePortrait`), `UPLOADS`, `LP_ROOT`, `PY`.

Python: `/opt/studio-venv` with numpy, opencv-python-headless, onnxruntime, Pillow (RAQM), librosa,
soundfile, faster-whisper, fonttools, brotli, torch (CPU, from PyPI). Thai font: `@fontsource/prompt` via `npm pack`, woff -> ttf with fontTools.

## Speed on a 4-CPU cloud session

- LivePortrait: about 4 s per frame, 3-5 min per 4.5 s shot.
- Render: about 10-15 min for 60 s.

## Next: real lip-sync (HeyGen)

LivePortrait moves the head and face but the mouth does not follow the words. For the chorus shots, use the
HeyGen API (`api.heygen.com`; key saved as an environment network secret, never in code):
upload a photo as a talking-photo avatar, send the chorus audio slice, poll the video, then drop
the returned clip into `anim/` under the shot's key so `render.py` picks it up (any fps; set `AFPS`).
See `HANDOFF.md`.
