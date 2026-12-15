# Synthetic video benchmark · 0.1.1

Use this short offline comparison to check what each profile keeps and how much space it saves on the same input. The [measurement script](bench/measure.py) generates all media in a temporary directory and removes it on exit.

## Reproduce the comparison

From the repository root, use Python 3.9+ and FFmpeg 5.0+ with `ffprobe`, `lavfi`, `libx264`, AAC and the hash muxer. No Python packages, network connection or personal video are required.

```sh
python3 -I -B bench/measure.py
```

On Windows, use `py -3` in place of `python3`. The command prints JSON with versions, source hashes, byte counts, savings, dimensions, frame rates and audio comparisons.

## Measured result

Run on macOS 27.2.1 arm64 with FFmpeg and ffprobe 9.0.2. Python 3.9.6 and 3.14.2 produced the same measurements.

| File | Resolution | Bytes | Space saved | Stereo AAC |
| --- | --- | ---: | ---: | --- |
| Input | 1920×1080 | 4,270,678 | — | Original |
| `stereo` | 1280×720 | 277,669 | 93.50% | Re-encoded |
| `quality` | 1920×1080 | 955,706 | 77.62% | Copied byte for byte |

The two-second clip uses the moving `testsrc2` pattern at 25 fps and a 440 Hz sine wave at 48 kHz. The source uses H.264 with the ultrafast preset, one video encoding thread, CRF 18 and stereo AAC at 192 kb/s. Both profiles start from this source and retain 25 fps.

Each run checks the input file's SHA-256 after each encode, compares the extracted AAC packet hashes, and checks the reported sizes against the files on disk. Savings use `100 × (1 − output bytes / input bytes)`, rounded to two decimal places.

The source favors fast generation and has a high bitrate. Its savings are specific to this clip. Real footage, encoder builds and thread counts can change the results. A smaller source can grow after encoding. Compare fine text and motion visually before choosing a profile.
