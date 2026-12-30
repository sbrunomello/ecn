# Repository state record

## Initial state

Isolated checkout of sbrunomello/ecn, main at b6699a807804c0e18c5ccb31bc9c37ac7f09017e.
The workspace directory was empty before cloning. The clone reported a clean main tracking origin/main.
The requested branch was created directly from that revision. The audit read all ten tracked documents.

~~~text
100644 blob 06555d7be9203d1a93ddd9f2723e436ea568c698    3562	AGENTS.md
100644 blob fe6611b018b109eab9e17b0466c6f7c4ac019b8d    2990	README.md
100644 blob 4ed8d3e59ce2cfb059623ea1d4fba3afa0a16b1b    5466	docs/COGNITIVE_ARCHITECTURE.md
100644 blob 9fcac012e551f6bc9eddc4efe7c12b46dca7e861    8426	docs/EXPERIMENTAL_PROTOCOL.md
100644 blob f47623c1014d746170904cd4da52970062a2f866    3565	docs/GLOSSARY.md
100644 blob 24f7a0758a9ab755ac6a7e3651139935faafad16    7471	docs/LEARNING_AND_EVOLUTION.md
100644 blob a1883c57851fbba1e4cca7f483031550df9e5673    8549	docs/MATHEMATICAL_MODEL.md
100644 blob 63157a1b39cf542cb7bcb5aa99ef2d045805c976    4081	docs/ROADMAP.md
100644 blob 429e3194caddada52a44461ed16a1fa23913efda    5329	docs/SCIENTIFIC_HYPOTHESES.md
100644 blob 613295a589ebd87bf2ebeb1fe17ec987d405e12c    5942	docs/THEORY.md
~~~

## Final state identity

Design commit 4d1bcb4923f3d252a97d49e1cefaf3a6182c2e17 contains the eight SDD documents.
The branch feature/goal-01-formal-reference-model adds only documentation and rendered design figures.
Canonical files can be compared byte-for-byte with the baseline using the commands below.
The initial validated design-and-evidence snapshot is ae548c86b3a21213cb23f293509090ab4994bd2f. The initial push tracked origin/feature/goal-01-formal-reference-model with an empty porcelain status. The publication revision is the head commit of the draft review linked in the [final report](../FINAL_REPORT.md).
Scientific review corrections started from the clean published draft at a9db95ad087993b9fcce314d54667aa58d37904d on the same branch. Compare that revision to the PR head to isolate the correction set.
A Git commit cannot include its own future object ID. Resolve the head and its tree from Git after checkout.

~~~sh
git status --short --branch
git rev-parse HEAD
git rev-parse 'HEAD^{tree}'
git diff --name-status b6699a807804c0e18c5ccb31bc9c37ac7f09017e HEAD
git diff --exit-code b6699a807804c0e18c5ccb31bc9c37ac7f09017e HEAD -- AGENTS.md README.md docs
git diff --check b6699a807804c0e18c5ccb31bc9c37ac7f09017e HEAD
~~~
