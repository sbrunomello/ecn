# Reproducing specification checks

From the root of the checkout, use Python 3 and PowerShell for the documentation checks. The following verification block reads files and checks exact design examples. The only programs it invokes are Git commands. It neither trains a model nor runs the experiment.

~~~python
from fractions import Fraction as F
from hashlib import sha256
from math import comb, isclose
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

root = Path.cwd()
base = "b6699a807804c0e18c5ccb31bc9c37ac7f09017e"
spec = root / "specs/goal-01"
ev = root / "evidence/goal-01"
required = {
    "SPEC", "MATHEMATICAL_REFERENCE", "ARCHITECTURE", "E01_PROTOCOL",
    "TECHNOLOGY_DECISION", "IMPLEMENTATION_PLAN", "TASKS", "TRACEABILITY"
}
assert {p.stem for p in spec.glob("*.md")} == required
assert {p.stem for p in ev.glob("*.md")} == {
    "README", "TIMELINE", "DECISION_LOG", "VALIDATION_REPORT", "FINAL_REPORT"
}
subprocess.run(["git", "diff", "--exit-code", base, "--", "AGENTS.md",
                "README.md", "docs"], check=True)
subprocess.run(["git", "diff", "--check", base], check=True)
docs = [root / "AGENTS.md", root / "README.md", *root.glob("docs/**/*.md"),
        *spec.glob("*.md"), *ev.rglob("*.md")]
links = 0
for page in docs:
    body = page.read_text(encoding="utf-8")
    prose = re.sub(r"(?ms)^(\x60{3}|~{3})[^\n]*\n.*?^\1[ \t]*$", "", body)
    for href in re.findall(r"\]\(([^)\s]+)\)", prose):
        if href.startswith(("https://", "http://")):
            continue
        dest = (page.parent / href).resolve()
        assert dest.is_relative_to(root) and dest.is_file(), (page, href)
        links += 1
print(f"Local links: {links} checked in {len(docs)} Markdown documents")
architecture = (spec / "ARCHITECTURE.md").read_text(encoding="utf-8")
blocks = re.findall(r"\x60{3}mermaid\n(.*?)\x60{3}", architecture, re.S)
figures = ["logical-architecture", "event-sequence", "art-lifecycle",
           "learning-cycle", "isolation"]
assert len(blocks) == len(figures) == 5
for name in figures:
    svg = ET.parse(ev / "artifacts" / (name + ".svg")).getroot()
    bounds = [float(x) for x in svg.attrib["viewBox"].split()]
    assert svg.tag.endswith("}svg") and min(bounds[2:]) > 0
    assert "Syntax error" not in "".join(svg.itertext())
print("Five Mermaid sources and five nonempty SVG viewports")
q = [F(1,3), F(1,9), F(1,9), F(1,3), F(1,9)]
p = [F(1,25) + F(4,5)*value for value in q]
assert sum(p) == 1 and p[3] == F(23,75) and p[4] == F(29,225)
assert F(1,25)/p[3] == F(3,23) and F(4,15)/p[3] == F(20,23)
assert (8-4)/256 == 0.015625
tail = sum(comb(32,k) for k in range(10))/2**32
assert isclose(tail, 0.010030803503468633) and 4*tail < 0.05
assert sum(comb(32,k) for k in range(11))/2**32 > 0.0125
assert 32*8*32 == 8192 and 64*32 == 2048
golden = sha256(bytes(32) + b"rules" + bytes(9)).digest()
assert golden.hex() == "334e1cda558c291b3629e15d77afde76d0de7a9cd833a580c2dbf1de36c58a05"
words = [int.from_bytes(golden[i:i+4], "big") for i in (0,4,8)]
assert (words[0]%6, words[1]%2, 1+words[2]%4) == (0,1,2)
ratings = [(3,3,1,3), (2,3,3,2), (2,3,2,3), (1,2,3,2)]
def scores(weights):
    return [sum(a*b for a,b in zip(weights,row)) for row in ratings]
assert scores((4,3,2,1)) == [26,25,24,18]
assert scores((3,3,3,1))[:2] == [24,26]
trace = (spec / "TRACEABILITY.md").read_text(encoding="utf-8")
assert all(f"H{i:02d}" in trace for i in range(1,7))
print("Mixture, credit, gate, schedule, seed fixture, ADR and exact sign bound: pass")
~~~

Extract and execute the block from the repository root:

~~~powershell
$checks = Get-Content -Raw evidence/goal-01/artifacts/VERIFICATION.md
[regex]::Match($checks, '(?s)~~~python\r?\n(.*?)\r?\n~~~').Groups[1].Value | py -
if ($LASTEXITCODE) { throw 'Documentation checks failed' }
~~~

## Build and render the figures

Install Mermaid CLI **11.12.0** in a temporary directory. Supply a Chromium executable available on the validation host. The output is five SVG design figures. Renderer-generated XML IDs can vary. Validate graph labels, structure and viewport as well as successful exit, rather than requiring identical randomized XML IDs.

~~~powershell
$toolDir = Join-Path ([IO.Path]::GetTempPath()) 'ecn-goal01-mermaid'
$env:PUPPETEER_SKIP_DOWNLOAD = 'true'
npm.cmd install --prefix $toolDir --no-audit --no-fund @mermaid-js/mermaid-cli@11.12.0
if ($LASTEXITCODE) { throw 'Mermaid CLI installation failed' }
$browser = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
@{executablePath=$browser} | ConvertTo-Json | Set-Content (Join-Path $toolDir 'browser.json')
$source = Get-Content -Raw specs/goal-01/ARCHITECTURE.md
$blocks = [regex]::Matches($source,'(?s)\x60{3}mermaid\r?\n(.*?)\x60{3}')
$names = 'logical-architecture','event-sequence','art-lifecycle','learning-cycle','isolation'
if ($blocks.Count -ne $names.Count) { throw 'Unexpected figure count' }
for ($i=0; $i -lt $blocks.Count; $i++) {
    $inputFile = Join-Path $toolDir ($names[$i]+'.mmd')
    $outputFile = Join-Path $toolDir ($names[$i]+'.svg')
    [IO.File]::WriteAllText($inputFile,$blocks[$i].Groups[1].Value)
    & (Join-Path $toolDir 'node_modules/.bin/mmdc.cmd') -p (Join-Path $toolDir 'browser.json') -i $inputFile -o $outputFile
    if ($LASTEXITCODE) { throw 'Figure render failed' }
}
~~~

For remote citation targets, request each linked HTTP(S) page with redirects enabled and record final status. The authenticated review URL, when present, is verified through GitHub. Use the baseline-wide Git checks in the [repository record](REPOSITORY.md).
