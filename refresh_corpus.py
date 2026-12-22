"""Capture real PyPI releases and ask uv, not WheelTrace, which targets have a usable wheel.

    WHEELTRACE=/path/to/wheeltrace python refresh_corpus.py

This needs the network. It is run by hand and its result is reviewed, because it replaces the
expectations that every later run is measured against. The snapshots show PyPI as it was on the
capture date. They are not a record of what these projects looked like when they were released.
"""

import json
import os
import subprocess
from pathlib import Path

CORPUS = Path(__file__).parent / "corpus"
WHEELTRACE = os.environ.get("WHEELTRACE", "wheeltrace")

# name -> version. Chosen for variety: pure, abi3, per-Python, one system only, source only.
RELEASES = {
    "cryptography": "44.0.0",
    "docopt": "0.6.2",
    "greenlet": "3.1.1",
    "idna": "3.10",
    "lxml": "5.3.0",
    "markupsafe": "3.0.2",
    "numpy": "2.2.1",
    "orjson": "3.10.12",
    "psutil": "6.1.1",
    "pydantic-core": "2.27.2",
    "pywin32": "308",
    "pyyaml": "6.0.2",
    "rapidfuzz": "3.11.0",
    "ruff": "0.8.4",
    "sampleproject": "4.0.0",
    "uvloop": "0.21.0",
}
# platform tag for WheelTrace -> the same system in uv's words
PLATFORMS = {
    "manylinux_2_28_x86_64": "x86_64-manylinux_2_28",
    "manylinux_2_28_aarch64": "aarch64-manylinux_2_28",
    "manylinux_2_17_x86_64": "x86_64-manylinux_2_17",
    "musllinux_1_2_x86_64": "x86_64-unknown-linux-musl",
    "macosx_14_0_arm64": "aarch64-apple-darwin",
    "macosx_14_0_x86_64": "x86_64-apple-darwin",
    "win_amd64": "x86_64-pc-windows-msvc",
}
PYTHONS = ("3.12", "3.13", "3.14")


def uv_finds_a_wheel(name: str, version: str, python: str, platform: str) -> bool:
    result = subprocess.run(
        ["uv", "pip", "compile", "-", "--quiet", "--no-config", "--no-deps",
         "--only-binary", ":all:", "--python-version", python,
         "--python-platform", platform],
        input=f"{name}=={version}\n", capture_output=True, text=True, check=False,
        env=os.environ | {"MACOSX_DEPLOYMENT_TARGET": "14.0"},
    )  # fmt: skip
    if result.returncode == 0:
        return True
    if "no wheels" in result.stderr or "no usable wheels" in result.stderr:
        return False
    raise SystemExit(f"uv gave no clear answer for {name} {python} {platform}:\n{result.stderr}")


def main() -> None:
    answers = {}
    for name, version in RELEASES.items():
        snapshot = CORPUS / "snapshots" / f"{name}.json"
        subprocess.run(
            [WHEELTRACE, "capture", "--project", name, "--version-id", version, "--online",
             "--output", snapshot, "--force", "--quiet"], check=True)  # fmt: skip
        lines = ["schema = 1", f'project = "{name}"', f'version = "{version}"']
        lines += ["", "[policy]", 'yanked = "allow"  # uv accepts an exact pin of a yanked file']
        for python in PYTHONS:
            for tag, platform in PLATFORMS.items():
                target = f"{tag}-py{python.replace('.', '')}"
                lines += ["", "[[targets]]", f'id = "{target}"', f'python = "{python}"',
                          f'platform = "{tag}"']  # fmt: skip
                answers.setdefault(name, {})[target] = uv_finds_a_wheel(
                    name, version, python, platform
                )
        (CORPUS / "manifests" / f"{name}.manifest.toml").write_text(
            "\n".join(lines) + "\n", encoding="utf-8"
        )
        print(name, version, sum(answers[name].values()), "of", len(answers[name]))
    uv = subprocess.run(["uv", "--version"], capture_output=True, text=True, check=True)
    document = {"judge": " ".join(uv.stdout.split()[:2]), "releases": RELEASES, "answers": answers}
    (CORPUS / "uv-answers.json").write_text(json.dumps(document, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
