# tg-compress

Compress local videos for Telegram with FFmpeg. This [Agent Skill](.agents/skills/tg-compress/SKILL.md) helps Codex choose a preset, create a separate MP4 and check the result. It runs locally and leaves posting to you.

**Requirements** · FFmpeg 5.0+ with `libx264`, AAC and `ffprobe` on your PATH. The [direct commands](.agents/skills/tg-compress/references/presets.md) work without Python. The optional helper needs Python 3.9+ and uses only the standard library.

## Use with Codex

Open this repository in Codex, or copy the entire [`tg-compress` folder](.agents/skills/tg-compress) to `.agents/skills/` in a project or `~/.agents/skills/` for personal use. Keep the reference file and script together. See the [Codex skills guide](https://learn.chatgpt.com/docs/build-skills) for discovery and installation.

Try a request in English or Russian.

> $tg-compress Prepare my screen recording for Telegram. Use mono for speech and compare the two file sizes.

> $tg-compress Ужми этот ролик для ТГ. Сохрани стерео и проверь, что надписи читаются.

> $tg-compress Inspect this recording and report its bitrate and MB per minute without converting it.

## Choose a preset

| Profile | Use for | x264 | Audio when present |
| --- | --- | --- | --- |
| `voice` | Speech, screencasts and commentary | slow, CRF 26 | AAC mono, 80 kb/s |
| `stereo` | Music or general use (default) | slow, CRF 26 | AAC stereo, 128 kb/s |
| `action` | Gameplay, sports and camera movement | slow, CRF 24 | AAC stereo, 128 kb/s |
| `sample` | An approximation of the reference stream clip | custom, CRF 28 | AAC stereo, 128 kb/s |

The presets export H.264 SDR with MP4 fast start. They preserve orientation, fit within 1280×720 or 720×1280, and cap the frame rate at 30 fps. Smaller inputs stay small. Silent clips stay silent.

**Trade-offs.** Encoding is lossy. CRF adapts to the scene, so a smaller file or an exact size is never guaranteed. The presets select the first video and audio tracks, omit soft subtitles and drop chapters. If extra tracks, 60 fps, HDR or a strict size cap matter, use a tailored workflow. The helper declines marked HDR and non-right-angle display transforms.

## Optional command line

Run from the repository root. Use `python` or `py -3` where appropriate.

```sh
python3 .agents/skills/tg-compress/scripts/compress.py check
python3 .agents/skills/tg-compress/scripts/compress.py inspect "input.mp4"
python3 .agents/skills/tg-compress/scripts/compress.py encode "input.mp4" "output.mp4" --profile voice
```

The helper reads the same recipes used by the agent. It stages the output, checks the selected streams and reports sizes, percentage saved and warnings as JSON. It refuses to overwrite existing files. Successful encoding does not measure subjective quality. Review fine text and motion at matching timestamps.

## Test

```sh
python3 tests/smoke.py
```

The suite generates short synthetic clips in a temporary directory. It covers the four presets, audio selection, rotation, silent input, Unicode paths, fast start, invalid input, HDR detection and overwrite protection. The suite and the `check` command use FFmpeg's `lavfi` test sources. No personal footage is required.
