"""Run regression suites against an installed WheelTrace and write a report.

    python run.py --wheeltrace PATH --out results [SUITE ...]

A suite is a folder with a cases.toml. Without suites, only the corpus in this repository runs.
Every case states the full expected answer: exit code, state of each check and finding codes.
Exit code 0 means that every case matched, 1 that something changed. Standard library only.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECKS = ("publisher", "availability", "content", "compatibility", "consumer")


class Tool:
    def __init__(self, path: str) -> None:
        self.path = str(Path(path).absolute()) if os.sep in path else path

    def __call__(self, *arguments: object, cwd: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [self.path, *map(str, arguments)],
            cwd=cwd, capture_output=True, text=True, encoding="utf-8", check=False, timeout=120,
        )  # fmt: skip


def digests(folder: Path) -> dict[str, str]:
    return {
        str(path.relative_to(folder)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


def answer(result: subprocess.CompletedProcess[str]) -> dict[str, object]:
    """Reduce a JSON report to the part that must never change by accident."""
    try:
        report = json.loads(result.stdout)
        return {
            "exit": result.returncode,
            "checks": {name: report["checks"][name]["state"] for name in CHECKS},
            "findings": sorted({item["code"] for item in report["findings"]}),
        }
    except (ValueError, KeyError):
        return {"exit": result.returncode, "error": result.stderr.strip()[-200:]}


def run_case(tool: Tool, case: dict[str, object], folder: Path) -> list[str]:
    """Return what is wrong. An empty list means that the case matched."""
    expected = {
        "exit": case["exit"],
        "checks": {name: "unassessed" for name in CHECKS} | case["checks"],
        "findings": sorted(case["findings"]),
    }
    before = digests(folder)
    with tempfile.TemporaryDirectory() as temporary:
        saved, shared = Path(temporary) / "run.json", Path(temporary) / "share.json"
        got = answer(tool("check", *case["check"], "--format", "json", "--save", saved, cwd=folder))
        problems = [
            f"{key}: expected {expected[key]}, got {got.get(key, got.get('error'))}"
            for key in expected
            if expected[key] != got.get(key)
        ]
        if saved.exists():
            if answer(tool("replay", saved, "--format", "json", cwd=folder)) != got:
                problems.append("replaying the saved evidence gave another answer")
            tool("export", saved, "--redact", "--output", shared, "--quiet", cwd=folder)
            copy = answer(tool("replay", shared, "--format", "json", cwd=folder))
            if (copy["exit"], copy.get("checks")) != (got["exit"], got.get("checks")):
                problems.append("the redacted copy gave another answer")
        else:
            problems.append("no evidence was saved")
    if digests(folder) != before:
        problems.append("the check changed an input file")
    return problems


def run_suite(tool: Tool, suite: Path) -> dict[str, object]:
    document = tomllib.loads((suite / "cases.toml").read_text("utf-8"))
    rows = []
    with tempfile.TemporaryDirectory() as temporary:
        folder = Path(temporary) / "suite"
        shutil.copytree(suite, folder, ignore=shutil.ignore_patterns(".git", ".venv", "results"))
        if (folder / "prepare.py").exists():
            subprocess.run(
                [sys.executable, "prepare.py"],
                cwd=folder, check=True, env=os.environ | {"WHEELTRACE": tool.path},
            )  # fmt: skip
        for case in document["case"]:
            problems = run_case(tool, case, folder)
            rows.append({"name": case["name"], "why": case["why"], "problems": problems})
    return {"title": document["title"], "rows": rows}


def run_corpus(tool: Tool) -> dict[str, object]:
    """Compare predictions about real releases with the recorded answers of uv."""
    corpus = HERE / "corpus"
    document = json.loads((corpus / "uv-answers.json").read_text("utf-8"))
    rows = []
    for name, answers in document["answers"].items():
        result = tool(
            "check", "--mode", "consumer",
            "--config", corpus / "manifests" / f"{name}.manifest.toml",
            "--registry", corpus / "snapshots" / f"{name}.json", "--format", "json", cwd=HERE,
        )  # fmt: skip
        try:
            findings = json.loads(result.stdout)["findings"]
        except (ValueError, KeyError):
            findings, problems = [], [f"no report, exit {result.returncode}"]
        else:
            unusable = {i for f in findings if f["severity"] != "note" for i in f["ids"]}
            problems = [
                f"{target}: uv {'finds a' if usable else 'finds no'} wheel, WheelTrace disagrees"
                for target, usable in answers.items()
                if usable == (target in unusable)
            ]
            if result.returncode != (0 if all(answers.values()) else 1):
                problems.append(f"unexpected exit code {result.returncode}")
        usable = sum(answers.values())
        rows.append(
            {
                "name": f"{name} {document['releases'][name]}",
                "why": f"{document['judge']} finds a wheel for {usable} of {len(answers)} targets",
                "problems": problems,
            }
        )
    return {"title": "Real PyPI releases, judged by uv", "rows": rows}


def cell(text: str) -> str:
    return text.replace("|", "\\|").replace("<", "&lt;").replace("\n", " ")


def markdown(suites: list[dict[str, object]], version: str, label: str) -> str:
    rows = [row for suite in suites for row in suite["rows"]]
    failed = sum(bool(row["problems"]) for row in rows)
    lines = [
        "# Regression results",
        "",
        f"**{'❌ ' + str(failed) + ' of ' if failed else '✅ all '}{len(rows)} cases "
        f"{'changed' if failed else 'matched'}**, {cell(version)}{', ' + label if label else ''}",
    ]
    for suite in suites:
        lines += [
            "",
            f"## {suite['title']}",
            "",
            "| Result | Case | What it shows |",
            "| --- | --- | --- |",
        ]
        for row in suite["rows"]:
            detail = "<br>".join(cell(item) for item in row["problems"][:5])
            lines.append(
                f"| {'❌' if row['problems'] else '✅'} | {cell(row['name'])} "
                f"| {cell(row['why'])}{'<br>**' + detail + '**' if detail else ''} |"
            )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--wheeltrace", default="wheeltrace", help="the executable to test")
    parser.add_argument("--out", type=Path, required=True, help="folder for the results")
    parser.add_argument("--label", default="", help="text for the report, such as a commit link")
    parser.add_argument("suites", type=Path, nargs="*")
    args = parser.parse_args()
    tool = Tool(args.wheeltrace)
    version = tool("--version", cwd=HERE).stdout.strip()
    suites = [run_corpus(tool), *(run_suite(tool, suite.resolve()) for suite in args.suites)]
    report = markdown(suites, version, args.label)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "RESULTS.md").write_text(report, encoding="utf-8")
    (args.out / "results.json").write_text(json.dumps(suites, indent=1) + "\n", encoding="utf-8")
    print(report)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(summary).open("a", encoding="utf-8") as stream:
            stream.write(report)
    return int(any(row["problems"] for suite in suites for row in suite["rows"]))


if __name__ == "__main__":
    sys.exit(main())
