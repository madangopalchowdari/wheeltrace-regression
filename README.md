# 🔁 wheeltrace-regression

[![Regression](https://github.com/madangopalchowdari/wheeltrace-regression/actions/workflows/regression.yml/badge.svg)](https://github.com/madangopalchowdari/wheeltrace-regression/actions/workflows/regression.yml)

Regression tests for [WheelTrace](https://github.com/madangopalchowdari/wheeltrace), run from the outside against real packages.

### 📊 [Latest results](https://github.com/madangopalchowdari/wheeltrace-regression/blob/results/README.md)

## What is tested

| Suite | Cases | Input | Who decides what is right |
| --- | --- | --- | --- |
| Corpus, in this repository | 16 releases, 336 targets | Real PyPI snapshots | **uv**, asked separately |
| [Publisher](https://github.com/madangopalchowdari/wheeltrace-testbed-publisher) | 9 | A C extension built in the run, simulated uploads | Written by hand |
| [Consumer](https://github.com/madangopalchowdari/wheeltrace-testbed-consumer) | 13 | Real locks of cryptography and greenlet | Written by hand |

Each suite case also checks that replaying the saved evidence gives the same answer, that the
redacted copy does too, and that no input file changed.

**The suites are tested as well.** Every run first tries a WheelTrace commit with two known wrong
verdicts. The run fails unless exactly these two are noticed.

## Run it

```sh
git clone https://github.com/madangopalchowdari/wheeltrace-regression
git clone https://github.com/madangopalchowdari/wheeltrace-testbed-publisher
git clone https://github.com/madangopalchowdari/wheeltrace-testbed-consumer
uv venv tool && uv pip install --python tool "git+https://github.com/madangopalchowdari/wheeltrace"
python wheeltrace-regression/run.py --wheeltrace tool/bin/wheeltrace --out results \
  wheeltrace-testbed-publisher wheeltrace-testbed-consumer
```

You need uv, Python 3.12 or later and a C compiler. Exit code 0 means that every case matched.

## When it runs

On every change of WheelTrace or of a test repository, once a week, and by hand for any commit.

## Limits

- The snapshots show PyPI on the day of capture. They do not show how these projects looked while
  they were being uploaded.
- uv's answers were recorded once, with the version named in the results. `refresh_corpus.py` asks
  again. Review the difference, because it replaces the expectations.
- No case installs or runs a wheel.
- The projects in the corpus have no connection with WheelTrace.
