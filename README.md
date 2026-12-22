# Regression results

**✅ all 38 cases matched**, wheeltrace 0.1.0rc1, [commit 4d6f2f0](https://github.com/madangopalchowdari/wheeltrace/commit/4d6f2f091ee79ef377c3bfdb29547719654c5ffe)

## Real PyPI releases, judged by uv

| Result | Case | What it shows |
| --- | --- | --- |
| ✅ | cryptography 44.0.0 | uv 0.13.13 finds a wheel for 21 of 21 targets |
| ✅ | docopt 0.6.2 | uv 0.13.13 finds a wheel for 0 of 21 targets |
| ✅ | greenlet 3.1.1 | uv 0.13.13 finds a wheel for 14 of 21 targets |
| ✅ | idna 3.10 | uv 0.13.13 finds a wheel for 21 of 21 targets |
| ✅ | lxml 5.3.0 | uv 0.13.13 finds a wheel for 14 of 21 targets |
| ✅ | markupsafe 3.0.2 | uv 0.13.13 finds a wheel for 14 of 21 targets |
| ✅ | numpy 2.2.1 | uv 0.13.13 finds a wheel for 14 of 21 targets |
| ✅ | orjson 3.10.12 | uv 0.13.13 finds a wheel for 14 of 21 targets |
| ✅ | psutil 6.1.1 | uv 0.13.13 finds a wheel for 18 of 21 targets |
| ✅ | pydantic-core 2.27.2 | uv 0.13.13 finds a wheel for 14 of 21 targets |
| ✅ | pywin32 308 | uv 0.13.13 finds a wheel for 2 of 21 targets |
| ✅ | pyyaml 6.0.2 | uv 0.13.13 finds a wheel for 14 of 21 targets |
| ✅ | rapidfuzz 3.11.0 | uv 0.13.13 finds a wheel for 14 of 21 targets |
| ✅ | ruff 0.8.4 | uv 0.13.13 finds a wheel for 21 of 21 targets |
| ✅ | sampleproject 4.0.0 | uv 0.13.13 finds a wheel for 21 of 21 targets |
| ✅ | uvloop 0.21.0 | uv 0.13.13 finds a wheel for 12 of 21 targets |

## Publisher: a real C extension, built here

| Result | Case | What it shows |
| --- | --- | --- |
| ✅ | Complete upload | Every built file is listed with the right digest |
| ✅ | Upload stopped | One of four files is listed when the deadline passes |
| ✅ | Upload still running | The same files before the deadline prove nothing yet |
| ✅ | Partial, then complete | A failed lookup in between does not spoil the final answer |
| ✅ | PyPI unreachable | Failed lookups never count as missing files |
| ✅ | Yanked file | A listed but yanked file is a gap |
| ✅ | Different content | The listed digest is not the digest of the file that was built |
| ✅ | Build job skipped | A file that was never built is a build gap, not a slow upload |
| ✅ | No build evidence | Without an inventory the publisher check cannot pass |

## Consumer: real locks for cryptography and greenlet

| Result | Case | What it shows |
| --- | --- | --- |
| ✅ | Complete lock, per-Python wheels | uv saved every greenlet file, so both systems are covered |
| ✅ | Complete lock, abi3 wheels | One cryptography wheel serves many Python versions |
| ✅ | Lock made during the upload | The upload of greenlet 3.1.1 took 74 minutes. A lock from minute 33 has no Alpine ARM wheel |
| ✅ | The same lock with its cutoff | `exclude-newer` may explain the missing wheel, so the answer is inconclusive |
| ✅ | Lock limited to one system | `environments` may explain the missing wheel |
| ✅ | Old Python left out on purpose | The lock needs Python 3.13, so it may omit the 3.12 file |
| ✅ | Old Python left out but needed | The same omission is a gap for someone who runs Python 3.12 |
| ✅ | No wheel exists | greenlet 3.1.1 has only source code for Python 3.14 |
| ✅ | pylock.toml | A real `uv export` covers both systems |
| ✅ | pylock.toml with an omission | The format does not record why a file is missing |
| ✅ | Unknown lock revision | A future format is declined, not guessed |
| ✅ | The locked wheel was yanked | Regression: this passed before commit 0f05470 |
| ✅ | Only one of several wheels compared | Regression: content was called verified before commit 0f05470 |

[Workflow run](https://github.com/madangopalchowdari/wheeltrace-regression/actions/runs/51167825780), 2026-12-22 20:57 UTC
