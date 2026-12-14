# Social Video Compressor

Compress videos locally with FFmpeg for social media, messaging apps, and online sharing. This [Agent Skill](.agents/skills/social-video-compressor/SKILL.md) helps an agent choose a preset, create a separate MP4 and verify the result. Your original stays intact. The skill does not post or upload videos.

**Requirements** · FFmpeg 5.0+ with `libx264`, AAC and `ffprobe` on your PATH. When Python 3.9+ is available, use the bundled script for automatic checks. It uses only the standard library. The [direct commands](.agents/skills/social-video-compressor/references/presets.md) work without Python.

## Use with your agent

The skill follows the [Agent Skills format](https://agentskills.io/specification). Choose an agent that can read local files and run FFmpeg. Copy the entire [`social-video-compressor` folder](.agents/skills/social-video-compressor) into **one** of the parent directories below. Use the project directory for one repository or the personal directory for all projects.

| Agent | Project directory | Personal directory | Explicit invocation |
| --- | --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `~/.claude/skills/` | `/social-video-compressor` |
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `.agents/skills/` | `~/.agents/skills/` | `$social-video-compressor` |
| [GitHub Copilot in VS Code](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) | `.github/skills/` | `~/.copilot/skills/` | `/social-video-compressor` |
| [OpenCode v2](https://opencode.ai/docs/skills/) | `.agents/skills/` | `~/.agents/skills/` | `@social-video-compressor` |

For example, Claude Code should find `.claude/skills/social-video-compressor/SKILL.md` in your project. Codex and OpenCode can discover the existing `.agents/skills/social-video-compressor/` directory when you open this repository. For another compatible agent, use its documented skill directory.

Keep `references/presets.md` alongside the instructions and scripts. It contains the commands used by both the agent and the Python helper. The optional [OpenAI interface metadata](.agents/skills/social-video-compressor/agents/openai.yaml) provides a display name and suggested prompt for clients that use it.

The table lists documented installation paths and invocation syntax. The automated tests exercise FFmpeg and the helper independently of the agent interface.

## Example requests

Ask naturally or prefix a request with the invocation from the table.

> Compress my screen recording for a social media post. Use mono for speech and compare the two file sizes.

> Ужми этот ролик для ТГ. Сохрани стерео и проверь, что надписи читаются.

> Compress this podcast teaser for Telegram. Keep Full HD and preserve the original AAC audio.

> Compress this gameplay clip for Discord. Keep the stereo audio and compare file sizes.

> Inspect the encoding settings of this clip and report its bitrate and MB per minute without converting it.

## Choose a preset

Choose based on the footage and audio. The same presets work for Telegram, WhatsApp, Discord and other apps. If the destination has a file size limit, include it in your request.

| Profile | Use for | x264 | Audio when present |
| --- | --- | --- | --- |
| `voice` | Speech, screencasts and commentary | slow, CRF 26 | AAC mono, 80 kb/s |
| `stereo` | Music or general use (default) | slow, CRF 26 | AAC stereo, 128 kb/s |
| `action` | Gameplay, sports and camera movement | slow, CRF 24 | AAC stereo, 128 kb/s |
| `quality` | Full HD, fine text and faces | slower, CRF 26 | Copy mono/stereo AAC-LC when available |

All presets export H.264 SDR with MP4 fast start at up to 30 fps. They preserve orientation and fit within 1280×720 (720×1280 for portrait) or 1920×1080 (1080×1920) for `quality`. Smaller inputs stay small. Silent clips stay silent.

The `quality` preset trades encoding time for detail. It copies mono or stereo AAC-LC without re-encoding. For other audio it encodes AAC at 48 kHz with a 192 kb/s target, preserving mono and downmixing multichannel audio to stereo. The JSON report identifies the audio mode as `copy`, `encode` or `silent`.

The older `--profile sample` remains available as an [extra recipe](.agents/skills/social-video-compressor/references/presets.md#sample).

**Trade-offs.** Encoding is lossy. CRF adapts to the scene, so a smaller file or an exact size is never guaranteed. The presets select the first video and audio tracks, omit soft subtitles and drop chapters. If extra tracks, 60 fps, HDR or a strict size cap matter, use a tailored workflow. The helper declines marked HDR and non-right-angle display transforms.

## Command line

Run from the repository root. Use `python` or `py -3` where appropriate.

```sh
python3 .agents/skills/social-video-compressor/scripts/compress.py check
python3 .agents/skills/social-video-compressor/scripts/compress.py inspect "input.mp4"
python3 .agents/skills/social-video-compressor/scripts/compress.py encode "input.mp4" "output.mp4" --profile quality
```

The helper reads the same recipes used by the agent. It stages the output, checks the selected streams and reports sizes, percentage saved and warnings as JSON. It refuses to overwrite existing files. Successful encoding does not measure subjective quality. Review fine text and motion at matching timestamps.

## Test

```sh
python3 tests/smoke.py
```

The suite generates short synthetic clips in a temporary directory. It covers all presets, AAC packet preservation, audio conversion and selection, rotation, silent input, Unicode paths, fast start, invalid input, HDR detection and overwrite protection. The suite and the `check` command use FFmpeg's `lavfi` test sources. No personal footage is required.
