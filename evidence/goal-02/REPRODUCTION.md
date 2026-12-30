# Development conformance

Run from the repository root with the [development lock](environment.lock). The package has no third-party runtime dependencies. Use a clean output directory. The development host lacked the build frontend, so the wheel was built using the locally installed pinned tools.

```powershell
py -3.14 -m pip wheel --no-index --no-build-isolation --no-deps --wheel-dir dist .
py -3.14 -S -m unittest discover -s tests -v
py -3.14 -m ruff check ecn tests
py -3.14 -S -m ecn.runner smoke --method ECN --output evidence/runs/replay
py -3.14 -S -m ecn.analysis reproduce --run-dir evidence/runs/replay
```

To regenerate [all method summaries](conformance.json) with the fixed public development seed, run the following in a fresh directory. Compare deterministic fields separately from CPU and elapsed time.

```python
from pathlib import Path
from ecn.runner import smoke
from ecn.learner.wire import encode

methods = ["ECN", "B0", "B1", "B2", "B3", "B4", "A0", "A1", "A2", "A3", "A4"]
results = {k: smoke(k) for k in methods}
Path("conformance.json").write_bytes(
    encode(dict(cohort="conformance", seed="15"*32, methods=results))
)
```

Each run consumes 256 fit events, 256 inner events, 32 frozen events and 512 adaptive events. The trained checkpoint is cloned for the adaptive arm. All output paths under evidence/runs are ignored in Git. The original ECN fixture is in evidence/runs/conformance-ecn on the development host. Public records reconstruct each graph from reset and ordered edits. The independent scorer checks realized diffs and losses. Per-event credit, shadow forecasts, candidate scores and the trained and final checkpoints are available locally.

## Verified fixture digests

| File | SHA-256 |
| --- | --- |
| fit.jsonl | 8081656a688143032b2892048831515704a3ffee9c4417af35e82cd8d4e83d61 |
| inner.jsonl | 7bcf367054220599e3d41e8238c1a3851c6a18657ca45584881324cb32beb99d |
| frozen.jsonl | 2b46bf53ed868d0e8cf302fc18ca530ab8e7a6bd3ce0a83022fa46f42efe5011 |
| adaptive.jsonl | 889c667565831600bae084b71c094879080b20ee53b544115474c9bc57fb258e |
| shadow.jsonl | 0e61d7160c7e6592f98fed75aa8d197d71ed86b91c6b84010766d8e88466db48 |
| credit.jsonl | 1b263d905b5fd99632178406df436ff9b407c244479f9cf96babc3cb9b222c49 |
| trained.json | 8e92739483df29b19fb21e9e742ef22396803bfd0b284d4ef28965ce52d1c29d |
| final.json | b81292784fffaac496692ea2bb3ce1f8451d940f3b495571516a10a6e39c305d |

The pilot and confirmation commands currently terminate before reading a manifest. These checks verify the refusal path. The pilot launcher needs a real supervised execution backend after host selection.

## Supervised conformance at 6d3c2c1

Use a new staging directory on a fast volume. This public fixture runs 33 episodes and does not use the pilot table. The preflight returns exit 1 on the current host because the synthetic read succeeded.

```powershell
py -3.14 -m unittest discover -s tests -v
py -3.14 -S -m ecn.evaluator.preflight
py -3.14 -S -m ecn.runner process-smoke --method ECN --output "$env:TEMP\ecn-process-replay"
py -3.14 -S -m ecn.analysis reproduce --run-dir "$env:TEMP\ecn-process-replay\ECN"
py -3.14 -m ecn.figures evidence/goal-02/conformance.json "$env:TEMP\ecn-figures" --timeline "$env:TEMP\ecn-process-replay\ECN"
```

The later checkpoint format includes graph reads. Its byte digest differs from the earlier checkpoint above. Compare the four public journals against the original hashes. The [plotting dependencies](plot.lock) apply only to offline analysis.
