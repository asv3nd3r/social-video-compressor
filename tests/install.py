"""Exercise a standalone folder install and a copy missing its recipes."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SKILL = Path(".agents/skills/social-video-compressor")
FILES = {"LICENSE", "SKILL.md", "agents/openai.yaml", "references/presets.md", "scripts/compress.py"}


def check(project):
    return subprocess.run(
        [sys.executable, "-I", "-B", SKILL / "scripts/compress.py", "check"],
        cwd=project, stdin=subprocess.DEVNULL, capture_output=True, timeout=120,
    )


def test_install(project):
    source = ROOT / SKILL
    if project.is_relative_to(ROOT) or (ROOT / "SKILL.md").exists():
        raise AssertionError("The test needs an external project and one nested skill.")
    if source.is_symlink() or any(p.is_symlink() for p in source.rglob("*")):
        raise AssertionError("The standalone installation must contain ordinary files.")
    installed = project / SKILL
    shutil.copytree(source, installed)
    actual = {p.relative_to(installed).as_posix() for p in installed.rglob("*") if p.is_file()}
    if actual != FILES:
        raise AssertionError(f"Missing {sorted(FILES - actual)}, extra {sorted(actual - FILES)}")
    notice = (installed / "LICENSE").read_bytes()
    if not notice.strip() or notice != (ROOT / "LICENSE").read_bytes():
        raise AssertionError("The installed license must match the repository license.")
    header = (installed / "SKILL.md").read_text(encoding="utf-8").split("\n---\n", 1)[0]
    if "license: MIT" not in header.splitlines():
        raise AssertionError("The skill must declare its MIT license.")

    result = check(project)
    if result.returncode:
        raise AssertionError(result.stderr.decode("utf-8", "replace"))
    report = json.loads(result.stdout)
    if report["ok"] is not True or report["tested"] != ["h264", "aac", 30]:
        raise AssertionError(f"Unexpected standalone check result: {report}")
    print("PASS standalone install with matching license and working recipes")

    # Change only the disposable copy. A fallback to the checkout would mask a broken install.
    recipes = installed / "references/presets.md"
    recipes.rename(recipes.with_suffix(".missing"))
    result = check(project)
    if result.returncode != 1 or "presets.md" not in json.loads(result.stderr)["error"]:
        raise AssertionError("The helper must identify the missing installed recipes.")
    print("PASS incomplete installation identifies the missing presets.md")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="Клип install ") as temp:
        test_install(Path(temp).resolve())
