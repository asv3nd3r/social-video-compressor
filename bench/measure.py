"""Compare two profiles on one generated local clip. Print JSON and keep no media."""

import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile


CLI = Path(__file__).resolve().parents[1] / ".agents/skills/social-video-compressor/scripts/compress.py"


def run(*command):
    result = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, timeout=180)
    if result.returncode or (command[0] == "ffmpeg" and result.stderr.strip()):
        raise RuntimeError(result.stderr.decode("utf-8", "replace")[-2000:])
    return result.stdout


def audio_hash(path):
    return run("ffmpeg", "-v", "error", "-nostdin", "-i", path, "-map", "0:a:0",
               "-c:a", "copy", "-f", "hash", "-hash", "sha256", "-").decode().strip()


def measure(folder):
    source = folder / "source.mp4"
    run("ffmpeg", "-v", "error", "-nostdin", "-n",
        "-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=25:duration=2",
        "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=2",
        "-c:v", "libx264", "-threads:v", "1", "-preset", "ultrafast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-ac", "2", "-b:a", "192k", source)
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    original_audio = audio_hash(source)
    size = source.stat().st_size
    summary = {
        "python": platform.python_version(),
        "ffmpeg": run("ffmpeg", "-version").decode("utf-8", "replace").splitlines()[0],
        "source": {"bytes": size, "sha256": digest, "audio": original_audio},
    }
    for profile, expected in (("stereo", (1280, 720, "encode")), ("quality", (1920, 1080, "copy"))):
        output = folder / (profile + ".mp4")
        report = json.loads(run(sys.executable, "-I", "-B", CLI, "encode", source, output,
                                "--profile", profile))
        if hashlib.sha256(source.read_bytes()).hexdigest() != digest:
            raise AssertionError(f"{profile} modified the source.")
        video = report["result"]
        actual = (video["width"], video["height"], report["audio_mode"])
        if actual != expected or video["fps"] != 25 or video["channels"] != 2:
            raise AssertionError(f"Unexpected {profile} streams: {video}")
        same_audio = audio_hash(output) == original_audio
        if same_audio != (profile == "quality"):
            raise AssertionError(f"Unexpected {profile} AAC packet comparison.")
        total = output.stat().st_size
        saved = round(100 * (1 - total / size), 2)
        if (report["original"]["bytes"], video["bytes"], report["saved_percent"]) != (size, total, saved):
            raise AssertionError(f"{profile} reported inconsistent sizes.")
        summary[profile] = {"bytes": total, "saved_percent": saved, "width": video["width"],
                            "height": video["height"], "fps": video["fps"],
                            "audio_mode": report["audio_mode"], "same_aac": same_audio}
    return summary


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="video benchmark ") as temp:
        print(json.dumps(measure(Path(temp)), indent=2))
