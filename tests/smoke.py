"""Offline smoke test for Social Video Compressor. Run with Python 3.9+ from any directory."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from fractions import Fraction


CLI = Path(__file__).resolve().parents[1] / ".agents" / "skills" / "social-video-compressor" / "scripts" / "compress.py"


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def run(*args, reject=False):
    result = subprocess.run(
        [str(arg) for arg in args], stdin=subprocess.DEVNULL, capture_output=True,
        timeout=120, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
    )
    # FFmpeg 6.1 can report a decoding error on stderr and still exit 0
    # with -xerror. Keep the CLI contract stricter: it must exit nonzero.
    error_log = (args[0] in ("ffmpeg", "ffprobe") and
                 ("-v", "error") in zip(args, args[1:]) and bool(result.stderr.strip()))
    failed = result.returncode != 0 or error_log
    if failed != reject:
        detail = (result.stderr + result.stdout).decode("utf-8", "replace")[-2400:]
        raise AssertionError(f"{args!r}: unexpected result (exit {result.returncode})\n{detail}")
    return result.stderr if reject else result.stdout


def cli(*args, reject=False):
    data = json.loads(run(sys.executable, "-B", CLI, *args, reject=reject))
    if reject:
        require(data.get("error"), f"{args!r}: expected a JSON error")
    return data


def reject_copy(source, output):
    previous = set(output.parent.iterdir())
    require(output not in previous, f"{output}: test requires an unused destination")
    cli("encode", source, output, reject=True)
    require(set(output.parent.iterdir()) == previous, f"{output}: partial or temporary file left behind")


def probe(path):
    metadata = json.loads(run(
        "ffprobe", "-v", "error", "-of", "json", "-show_streams", "-show_format",
        "-i", path,
    ))
    video = [s for s in metadata["streams"] if s["codec_type"] == "video"]
    audio = [s for s in metadata["streams"] if s["codec_type"] == "audio"]
    require(len(video) == 1, f"{path}: expected one video stream")
    return video[0], audio, float(metadata["format"]["duration"])


def make(path, size, fps, sound=False, pq=False):
    args = ["ffmpeg", "-v", "error", "-nostdin", "-n", "-f", "lavfi",
            "-i", f"testsrc2=size={size}:rate={fps}:duration=1"]
    if sound:
        args += ["-f", "lavfi", "-i", "sine=frequency=330:sample_rate=48000:duration=1",
                 "-c:a", "aac", "-ac", "2"]
    args += ["-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p"]
    if pq:
        args += ["-color_primaries", "bt2020", "-colorspace", "bt2020nc",
                 "-color_trc", "smpte2084", "-x264-params",
                 "transfer=smpte2084:colorprim=bt2020:colormatrix=bt2020nc"]
    run(*args, path)


def verify(path, width, height, fps, channels, seconds=1):
    video, audio, duration = probe(path)
    require((video["width"], video["height"]) == (width, height), f"{path}: dimensions")
    require(Fraction(video["avg_frame_rate"]) == fps, f"{path}: fps")
    require(abs(duration - seconds) < 0.1, f"{path}: duration {duration}")
    require(video["codec_name"] == "h264" and video["pix_fmt"] == "yuv420p", f"{path}: format")
    require(len(audio) == int(bool(channels)), f"{path}: audio streams")
    if channels:
        require(audio[0]["codec_name"] == "aac" and audio[0]["channels"] == channels,
                f"{path}: audio codec/channels")
    data = path.read_bytes()
    require(data.index(b"moov") < data.index(b"mdat"), f"{path}: fast start")
    run("ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", path, "-f", "null", "-")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_corrupt_input(folder):
    source = Path("damaged.mp4")
    run("ffmpeg", "-nostdin", "-v", "error", "-n", "-f", "lavfi", "-i",
        "testsrc2=s=320x180:r=24:d=4", "-f", "lavfi", "-i", "sine=d=4",
        "-c:v", "libx264", "-preset", "ultrafast", "-g", "24", "-c:a", "aac", source)
    packets = json.loads(run(
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "packet=pos,size", "-of", "json", "-i", source,
    ))["packets"]
    require(len(packets) == 96, "expected 96 video packets before corruption")
    # Leave the MP4 index, timestamps and audio intact. A duration check alone
    # cannot detect the frozen frames produced by a permissive decoder.
    with source.open("r+b") as stream:
        for packet in packets[40:76]:
            stream.seek(int(packet["pos"]))
            stream.write(bytes(int(packet["size"])))
    prior = digest(source)
    run("ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", source,
        "-map", "0:v:0", "-f", "null", "-", reject=True)
    reject_copy(source, folder / "damaged.mp4")
    require(digest(source) == prior, "damaged input modified")
    print("PASS corrupt H.264 packets rejected without publishing a copy")


def test_selected_tracks(folder):
    source, output = Path("dualshort.mp4"), folder / "dualshort.mp4"
    run("ffmpeg", "-nostdin", "-v", "error", "-n", "-f", "lavfi", "-i",
        "testsrc2=s=320x180:r=24:d=2", "-f", "lavfi", "-i", "sine=d=2",
        "-f", "lavfi", "-i", "sine=frequency=880:d=6",
        "-map", "0:v", "-map", "1:a", "-map", "2:a", "-c:v", "libx264",
        "-preset", "ultrafast", "-c:a", "aac", source)
    _, tracks, duration = probe(source)
    require(len(tracks) == 2 and abs(duration - 6) < 0.1, "missing longer second audio track")
    report = cli("encode", source, output)
    require(any("audio" in message.lower() for message in report["warnings"]),
            "missing warning about omitted audio")
    verify(output, 320, 180, 24, 2, seconds=2)
    print("PASS duration follows the selected tracks, omitted audio reported")


def test_rotation(folder):
    source = Path("unrotated.mp4")
    make(source, "320x180", 25)
    display_rotation = b"-display_rotation" in run("ffmpeg", "-hide_banner", "-h", "full")
    for angle in (90, 91):
        rotated = Path(f"rotation-{angle}.mp4")
        output = folder / rotated
        args = ["ffmpeg", "-nostdin", "-v", "error", "-n"]
        if display_rotation:
            args += ["-display_rotation", str(angle)]
        args += ["-i", source, "-c", "copy"]
        if not display_rotation:  # FFmpeg 5.1
            args += ["-metadata:s:v:0", f"rotate={angle}"]
        run(*args, rotated)
        video, _, _ = probe(rotated)
        if not any("rotation" in side for side in video.get("side_data_list", [])):
            print(f"SKIP rotation {angle} degrees: no display matrix written by FFmpeg")
            continue
        if angle == 90:
            cli("encode", rotated, output)
            verify(output, 180, 320, 25, 0)
            print("PASS 90-degree rotation produces portrait video")
        else:
            # ffprobe can truncate a 91-degree matrix to an integer 90.
            reject_copy(rotated, output)
            print("PASS non-right-angle rotation rejected without publishing a copy")


def test_single_frame(folder):
    source, output = Path("one-frame.mp4"), folder / "one-frame.mp4"
    run("ffmpeg", "-nostdin", "-v", "error", "-n", "-f", "lavfi", "-i",
        "testsrc2=s=320x180:r=120:d=1", "-frames:v", "1", "-c:v", "libx264", source)
    cli("encode", source, output)
    verify(output, 320, 180, 30, 0, seconds=1 / 30)
    video, _, _ = probe(output)
    require(int(video["nb_frames"]) == 1, "expected exactly one frame")
    print("PASS single frame retained when capping 120 fps at 30 fps")


def audio_hash(path):
    return run("ffmpeg", "-nostdin", "-v", "error", "-i", path, "-map", "0:a:0",
               "-c:a", "copy", "-f", "hash", "-")


def test_quality(folder, landscape):
    output = folder / "quality.mp4"
    report = cli("encode", landscape, output, "--profile", "quality")
    verify(output, 1920, 1080, 25, 2)
    require(report["audio_mode"] == "copy" and audio_hash(output) == audio_hash(landscape),
            "quality changed stereo AAC packets")
    print("PASS quality: Full HD preserved, stereo AAC payload identical")

    source, output = Path("tall.mp4"), folder / "tall.mp4"
    make(source, "1152x2048", 60)
    report = cli("encode", source, output, "--profile", "quality")
    verify(output, 1080, 1920, 30, 0)
    require(report["audio_mode"] == "silent", "unexpected audio report")
    print("PASS quality: oversized portrait capped at 1080x1920, 30 fps, silent")

    for codec, channels in [("aac", 1), ("pcm_s16le", 1), ("pcm_s16le", 6)]:
        source = Path(f"{codec}-{channels}.mov")
        output = folder / source.with_suffix(".mp4")
        run("ffmpeg", "-nostdin", "-v", "error", "-n", "-f", "lavfi", "-i",
            "testsrc2=s=320x180:r=24:d=1", "-f", "lavfi", "-i", "sine=d=1",
            "-c:v", "libx264", "-preset", "ultrafast", "-c:a", codec, "-ac", channels, source)
        report = cli("encode", source, output, "--profile", "quality")
        verify(output, 320, 180, 24, min(channels, 2))
        if codec == "aac":
            require(report["audio_mode"] == "copy" and audio_hash(output) == audio_hash(source),
                    "quality changed mono AAC packets")
        else:
            require(report["audio_mode"] == "encode", "expected AAC fallback")
        if channels > 2:
            require(any("downmix" in w.lower() for w in report["warnings"]), "missing downmix warning")
        print(f"PASS quality: {codec} {channels}ch, {report['audio_mode']}, no upscaling")


def test():
    cli("check")
    landscape = Path("Экран [тест] & (100%) ! '1'.mp4")
    portrait = Path("Вертикаль 60.mp4")
    hdr = Path("PQ.mp4")
    make(landscape, "1920x1080", 25, sound=True)
    make(portrait, "1080x1920", 60)
    make(hdr, "320x180", 25, pq=True)
    originals = {p: digest(p) for p in (landscape, portrait, hdr)}
    cli("inspect", landscape)
    require(set(Path.cwd().iterdir()) == {p.absolute() for p in originals}, "inspect wrote files")
    folder = Path("Результат & [копии]")
    folder.mkdir()
    for profile, channels in [("voice", 1), ("stereo", 2), ("sample", 2)]:
        output = folder / f"Экран (25) ! {profile}.mp4"
        cli("encode", landscape, output, "--profile", profile)
        verify(output, 1280, 720, 25, channels)
        print(f"PASS {profile}: 1080p -> 720p, 25 fps, AAC {channels}ch")
    action = folder / "action.mp4"
    cli("encode", portrait.resolve(), action.resolve(), "--profile", "action")
    verify(action, 720, 1280, 30, 0)
    print("PASS action: portrait, 60 -> 30 fps, silent")
    prior = digest(action)
    cli("encode", landscape, action, "--profile", "voice", reject=True)
    require(digest(action) == prior, "existing output modified")
    cli("encode", landscape, landscape.resolve(), "--profile", "stereo", reject=True)
    print("PASS overwrite rejection for existing output and input")
    video, _, _ = probe(hdr)
    require(video.get("color_transfer") == "smpte2084" and
            video.get("color_primaries") == "bt2020" and video.get("color_space") == "bt2020nc",
            "test fixture lacks explicit HDR/PQ metadata")
    cli("encode", hdr, folder / "hdr.mp4", "--profile", "voice", reject=True)
    require(len(list(folder.iterdir())) == 4, "unexpected output or temporary files")
    require(all(digest(p) == old for p, old in originals.items()), "an input changed")
    print("PASS PQ rejection, all originals intact")
    test_quality(folder, landscape)
    test_corrupt_input(folder)
    test_selected_tracks(folder)
    test_rotation(folder)
    test_single_frame(folder)


if __name__ == "__main__":
    original_directory = Path.cwd()
    with tempfile.TemporaryDirectory(prefix="social-video-compressor-qa-") as temp:
        try:
            os.chdir(temp)
            test()
        finally:
            os.chdir(original_directory)
