# Social Video Compressor Skill for AI Agents

[![Latest release](https://img.shields.io/github/v/release/asv3nd3r/social-video-compressor-skill)](https://github.com/asv3nd3r/social-video-compressor-skill/releases/latest)
[![MIT License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Test FFmpeg presets](https://github.com/asv3nd3r/social-video-compressor-skill/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/asv3nd3r/social-video-compressor-skill/actions/workflows/test.yml)

Compress videos locally with FFmpeg in **Codex, Claude Code or Antigravity** and other [Agent Skills](https://agentskills.io/) clients. Get a verified MP4 copy and a size comparison. Your original stays intact. The skill never uploads your video.

## Install

Run this in your project and choose your agent. Add `--global` to install for all projects.

```sh
npx skills add asv3nd3r/social-video-compressor-skill
```

[Download the install ZIP](https://github.com/asv3nd3r/social-video-compressor-skill/releases/latest/download/social-video-compressor-skill.zip) · [View on Skills.sh](https://www.skills.sh/asv3nd3r/social-video-compressor-skill/social-video-compressor) · [Skills CLI](https://github.com/vercel-labs/skills)

**Requirements** · FFmpeg 5.0+ with `libx264`, AAC and `ffprobe` on your PATH. The optional Python 3.9+ helper uses only the standard library. The [direct FFmpeg commands](.agents/skills/social-video-compressor/references/presets.md) also work without Python.

**Installer** · The `npx` command uses npm and Node.js. [Skills CLI 1.11.0](https://github.com/vercel-labs/skills/blob/v1.11.0/package.json#L160-L162) declares Node.js 22.20+. The ZIP works without Node.js or npm.

Or paste this into your agent to install the skill in the current project.

```text
Install https://github.com/asv3nd3r/social-video-compressor-skill in this project.
Copy the entire .agents/skills/social-video-compressor folder into .agents/skills/
for Codex or Antigravity, or .claude/skills/ for Claude Code. Keep the subfolders intact.
Do not overwrite an existing installation. Check for FFmpeg and ffprobe.
If Python 3.9+ is available, run python3 scripts/compress.py check from the skill folder.
```

Then try this request with a local video.

> Compress this podcast teaser for Telegram. Keep Full HD and the original AAC audio if possible. Compare the file sizes.

<details>
<summary>Manual installation, agent directories, invocation and upgrades</summary>

Extract the `social-video-compressor` folder from the install ZIP or copy [the skill folder](.agents/skills/social-video-compressor) from this repository. Place it in **one** directory below. Use a project directory for one repository or a personal directory for all projects.

| Agent | Project directory | Personal directory | Explicit invocation |
| --- | --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `~/.claude/skills/` | `/social-video-compressor` |
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/` | `~/.agents/skills/` | `$social-video-compressor` |
| [Antigravity](https://antigravity.google/docs/skills/) | `.agents/skills/` | `~/.gemini/config/skills/` | `/social-video-compressor` in the CLI |
| [GitHub Copilot in VS Code](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) | `.github/skills/` | `~/.copilot/skills/` | `/social-video-compressor` |
| [OpenCode v2](https://opencode.ai/docs/skills/) | `.agents/skills/` | `~/.agents/skills/` | `@social-video-compressor` |

For example, Codex should find `.agents/skills/social-video-compressor/SKILL.md` in your project. Keep `references/presets.md` alongside the scripts because the Python helper reads the FFmpeg commands from it. If the skill does not appear, start a new chat in the project.

`~` means your home folder. On Windows, open `%USERPROFILE%` in File Explorer. Use `py -3` instead of `python3` if needed.

**Upgrading from 0.1.0.** Preserve any local edits outside the skills directory. For a CLI installation, rerun the install command with the same scope. For a manual install, move the old folder elsewhere and replace it with the whole new folder, including `LICENSE` and `references/presets.md`. From the installed folder run `python3 scripts/compress.py check`. The check uses a generated clip and leaves no media behind.

The table lists documented paths and invocation syntax. The automated tests exercise FFmpeg and the helper independently of each agent interface.

</details>

## Example results

We compressed the same 37-second podcast teaser twice, starting from the original each time. The source was a 1920×1080 H.264 MP4 at 25 fps with stereo AAC-LC audio.

| Profile | Resolution | File size | Space saved | Audio |
| --- | --- | ---: | ---: | --- |
| Original | 1920×1080 | 14.09 MB | — | Stereo AAC-LC |
| `quality` | 1920×1080 | 4.61 MB | 67.3% | Original audio copied |
| `stereo` | 1280×720 | 2.34 MB | 83.4% | Stereo AAC re-encoded |

Both copies retained 25 fps. The `quality` audio matched the source byte for byte. We measured local files before upload using v0.1.0 and FFmpeg 9.0.2 on macOS (1 MB = 1,000,000 bytes). Results vary by source. Already compressed clips can grow when re-encoded.

To reproduce the comparison method without the original footage, run `python3 -I -B bench/measure.py` from a clone. The [synthetic benchmark](BENCHMARKS.md) compares the same two profiles on a generated two-second input and verifies the audio and file sizes. Its numbers are specific to that input.

## Example requests

Ask in your own words or use the explicit invocation for your agent.

> Compress my screen recording for a social media post. Use mono for speech and compare the two file sizes.

> Compress this clip for Telegram. Keep stereo audio and check that the captions are readable.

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

## Development

Run these offline checks from a full clone with Python 3.9+ and the FFmpeg tools on PATH.

```sh
python3 -I -B tests/install.py
python3 -I -B tests/smoke.py
python3 -I -B bench/measure.py
```

The [standalone installation test](tests/install.py) copies the skill outside the repository, verifies the license, runs `check` and confirms that missing recipes cause a clear failure. The [CI workflow](.github/workflows/test.yml) targets Linux, macOS and Windows.

The smoke suite generates short synthetic clips in a temporary directory. It covers all presets, AAC packet preservation, audio conversion and selection, rotation, silent input, Unicode paths, fast start, invalid input, HDR detection and overwrite protection. The suite and the `check` command use FFmpeg's `lavfi` test sources. No personal footage is required.

Skills CLI 1.11.0 copied all five files from a local checkout into fresh projects for Codex, Claude Code and Antigravity on macOS. These checks verify file placement. They do not exercise conversations inside the agents.

### Build the install ZIP

Use a clean checkout and Python 3.9+ with the standard library. The packaging step does not run FFmpeg.

```sh
python3 -I tools/build_zip.py --check
python3 -I tools/build_zip.py
```

The first command verifies two in-memory builds. The second creates `social-video-compressor-skill.zip` in the current directory and prints its SHA-256. It refuses to overwrite an existing file. The archive contains exactly five files under `social-video-compressor/`, including one MIT notice. Keep the root and installed copies of `LICENSE` identical.

The builder fixes paths, order, timestamps and permissions. Use the same Python and zlib versions for byte-for-byte comparisons. To prepare a separate release directory with reports and a manifest, run the following from a local Skill Publisher 0.3.0 installation, substituting the paths and intended version.

```sh
python3 -I scripts/publish.py prepare "/path/to/social-video-compressor-skill" --strict --repo asv3nd3r/social-video-compressor-skill --version 0.1.1 --out "/path/to/new-release"
```

For a version already tagged in the checkout, add `--rebuild --tag v0.1.1` to verify that the install files match the tag. Review the checksum and release notes before publishing.

[MIT license](LICENSE) · [Changelog](CHANGELOG.md) · [Benchmarks](BENCHMARKS.md)
