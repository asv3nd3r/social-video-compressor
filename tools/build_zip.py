"""Build a reproducible install ZIP with Python 3.9+ and the standard library."""
import argparse
import hashlib
import io
import stat
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "social-video-compressor"
ASSET = "social-video-compressor-skill.zip"
SKILL = ROOT / ".agents" / "skills" / NAME
FILES = {"LICENSE", "SKILL.md", "agents/openai.yaml", "scripts/compress.py", "references/presets.md"}


def payload():
    paths = list(SKILL.rglob("*"))
    if SKILL.is_symlink() or any(p.is_symlink() or not (p.is_dir() or p.is_file()) for p in paths):
        raise ValueError("Remove links and special files from the skill.")
    found = {p.relative_to(SKILL).as_posix() for p in paths if p.is_file()}
    if found != FILES:
        raise ValueError(f"Unexpected or missing install files: {sorted(found ^ FILES)}")
    data = {name: (SKILL / name).read_bytes() for name in sorted(FILES)}
    if not all(data.values()) or data["LICENSE"] != (ROOT / "LICENSE").read_bytes():
        raise ValueError("Expected nonempty files and identical license notices.")
    return data


def build(data):
    # Match Skill Publisher's order, timestamp, Unix permissions and compression.
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for path, content in data.items():
            info = zipfile.ZipInfo(f"{NAME}/{path}", (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            mode = 0o755 if path.startswith("scripts/") and content.startswith(b"#!") else 0o644
            info.external_attr = (stat.S_IFREG | mode) << 16
            archive.writestr(info, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify two builds without writing a file")
    args = parser.parse_args()
    data = payload()
    raw = build(data)
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        if archive.namelist() != [f"{NAME}/{path}" for path in data]:
            raise ValueError("Unexpected archive layout.")
        for path, content in data.items():
            if archive.read(f"{NAME}/{path}") != content:
                raise ValueError(f"Wrong contents for {path}.")
    if args.check:
        if raw != build(payload()):
            raise ValueError("Repeat build produced different bytes.")
    else:
        with Path(ASSET).open("xb") as target:
            target.write(raw)
    print(f"{hashlib.sha256(raw).hexdigest()}  {ASSET}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        raise SystemExit(f"Cannot build install ZIP ({error}).") from None
