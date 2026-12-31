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

The original pilot command terminated before reading a manifest. The current launcher requires the operational authorization below. Confirmation remains disabled.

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

## Windows AppContainer

```powershell
py -3.14 -W error::ResourceWarning -m unittest discover -s tests -v
py -3.14 -S -m unittest discover -s tests -p test_isolation.py -v
py -3.14 -S -m unittest discover -s tests -p test_program.py -v
```

The [restricted method results](restricted-methods.json) used the following public fixture. The script requires Windows, CPython 3.14.6 and a new local directory.

```python
from pathlib import Path
from tempfile import mkdtemp
from ecn.evaluator.container import AppContainer
from ecn.evaluator.preflight import canary
from ecn.evaluator.supervisor import package
from ecn.evaluator.job import run_job, small_schedule
from ecn.evaluator.audit import check_job
from ecn.figures import paired

root = Path(mkdtemp(prefix="ecn-fixture-"))
worker = root / "worker.pyz"
package(worker)
rows = {}
for method in ("ECN","B0","B1","B2","B3","B4","A0","A1","A2","A3","A4"):
    with AppContainer() as launcher:
        assert canary(launcher)
        rows[method] = run_job(worker, method, bytes([21])*32, small_schedule(),
                               root / method, launcher=launcher)
    check_job(root / method)
print(paired(rows))
```

## Operational manifest

The evaluator requires an owner-provided JSON file outside Git with these fields.

| Field | Meaning |
| --- | --- |
| owner, approval | Owner identity and reference to the actual decision |
| host, backend | Exact machine name and AppContainer |
| staging | Absolute local staging directory |
| archives, reservations | Two absolute independent paths and corresponding approved reservation identifiers |
| seed_table, commitment | Restricted absolute table path and matching SHA-256, or a fresh path with commitment value draw |
| capacity_plan_sha256 | Optional digest of the [reviewed plan](CAPACITY.md) only when explicitly approved |

The owner manifest is a trusted external authorization record. Its fields alone cannot prove that a reservation exists. The launcher checks separate volumes, current free space, host capacity, token restrictions and synthetic restoration before touching private data. The owner must verify physical independence, reservation and access controls. No manifest has been issued for the current host.

```powershell
py -3.14 -m ecn.runner pilot --config configs/e01-v2.json --manifest private/pilot.json
```

Use the offline plotting environment for this command. The launcher uses a fresh staging run ID and produces the physical ledger, summary, charts and resource projections only after the required jobs. The confirmation command remains disabled.

## Independent review and locality plot

Run the restricted fixture above first. In the same Python session, use the following commands to recompute the public review from the journals. The archive timings describe the original temporary copies. The review serializes tuple keys as JSON arrays.

```python
import json
from ecn.evaluator.review import review, comparisons
from ecn.learner.wire import encode
from ecn.figures import locality_plot

reference = Path("evidence/goal-02")
saved = json.loads((reference / "review-conformance.json").read_bytes())
reviews = {method: review(root / method) for method in rows}
assert json.loads(encode(reviews)) == saved["reviews"]
assert comparisons([rows]) == saved["comparisons"]
data = json.loads((reference / "figures/locality.json").read_bytes())
locality_plot(data["worlds"], root / "figures", data["cohort"])
```

The public worker digest identifies the historical package. Compare the deterministic records independently of elapsed time and package changes. For a completed approved pilot, point the audit at the staging run and both matching archive run directories. Use an existing temporary scratch parent with access restricted to the reviewer.

```powershell
py -3.14 -S -m ecn.analysis reproduce --run-dir $run --archives $primary $mirror --scratch $scratch
```

## D: operational amendment

The [approved layout](../../specs/goal-02/PILOT_STORAGE.md) supersedes the development layout for this pilot. The evaluator uses D: for scratch and the manifest in D:\ECN-private. The registered seed path and commitment belong to the unique pilot. The command below is the original execution entry point for a new authorized run. For this completed pilot, use the offline commands below. Use the public analysis command above for verification after completion.

```powershell
$env:TEMP = 'D:\ECN-staging'
$env:TMP = $env:TEMP
$env:MPLCONFIGDIR = 'D:\ECN-staging\mpl'
py -3.14 -m ecn.runner pilot --config configs/e01-v2.json --manifest D:\ECN-private\pilot.json
```

The execution log includes per-event work and timing in a separate work.jsonl. It is excluded from semantic trace comparisons. Digitally verify each ordered archive manifest and every stored and decoded SHA-256 digest. The two copies are logical replicas on the same disk.

## Completed pilot · offline review

Use the registered build and the original directories. The following commands only read the archived evidence and create fresh analysis output. Keep the seed table in the restricted directories. The public inventory excludes the private files. Verify the two seed tables against the published SHA-256 commitment separately as an authorized evaluator.

```powershell
$id = 'e01-1c2958fd08454f62b59c7cf80eaba610'
$run = Join-Path D:\ECN-staging $id
$primary = Join-Path D:\ECN-archive $id
$mirror = Join-Path D:\ECN-backup $id
$scratch = 'D:\ECN-staging'
py -3.14 -S -m ecn.analysis reproduce --run-dir $run --archives $primary $mirror --scratch $scratch > D:\ECN-staging\review.json
py -3.14 -S evidence/goal-02/pilot_report.py $run $primary $mirror D:\ECN-staging\results.json
Get-FileHash $primary\inventory.json,$mirror\inventory.json
```

The independent review verifies both copies and recalculates the public analysis without invoking a learner. Compare the JSON values with [analysis](pilot/analysis.json) and [results](pilot-results.json). Compare both inventory digests with [the public commitment](pilot/inventory.sha256). The published preflight omits the machine name. The private seeds are excluded from the public review.

Run the following from the project root with the plotting lock. The script restores each ECN job from the primary copy into a fresh staging directory and checks all chart files against the original bytes.

```python
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from ecn.figures import chronology, locality_plot, plots
from ecn.evaluator.program import restore_job

base = Path("evidence/goal-02/pilot")
archive = Path(r"D:\ECN-archive\e01-1c2958fd08454f62b59c7cf80eaba610")
with TemporaryDirectory(dir=r"D:\ECN-staging") as scratch:
    root = Path(scratch)
    figures = root / "figures"
    plots(json.loads((base / "summary.json").read_bytes())["worlds"], figures, "pilot")
    cells = json.loads((base / "figures/locality.json").read_bytes())
    locality_plot(cells["worlds"], figures, "pilot")
    for i in range(4):
        with TemporaryDirectory(dir=root) as temporary:
            restored = Path(temporary) / "ECN"
            restore_job(archive / f"pilot/{i}/ECN", restored)
            chronology(restored, figures / str(i), "pilot")
    for path in (base / "figures").rglob("*"):
        if path.is_file():
            assert (root / path.relative_to(base)).read_bytes() == path.read_bytes()
```
