# Reproducing specification checks

From the root of the checkout, use Python 3 and PowerShell for the documentation checks. The following verification block reads files and checks exact design examples. The only programs it invokes are Git commands. It neither trains a model nor runs the experiment.

~~~python
from fractions import Fraction as F
from hashlib import sha256
from math import comb, factorial, isclose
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
tail9 = F(sum(comb(32,k) for k in range(9)), 2**32)
tail10 = tail9 + F(comb(32,9), 2**32)
assert tail9 < F(1,100) < tail10 and isclose(float(tail9), 0.0035001833457499743)
assert F(sum(comb(32,k) for k in range(24,33)), 2**32) == tail9
assert 1 - 5*tail9 > F(95,100) and 5*tail10 > F(5,100)
margin = F(1,20)
assert sorted([margin]*8 + [2*margin]*24)[8] > margin
assert sorted([margin]*9 + [2*margin]*23)[8] == margin

# Exact arithmetic oracle for the single illustrative B4 selection fixture.
def fixture_evidence(row, head):
    a, b = row[0], row[head]
    n = sum(row)
    c = n-a-b
    return F(12*factorial(a)*factorial(b)*factorial(c+2),
             3**c * factorial(n+4))
zero = (0,0,0,0,0)
left, right, whole = (0,8,0,0,0), (0,0,8,0,0), (0,8,8,0,0)
heads = range(1,5)
scores_b4 = {(-1,k): fixture_evidence(whole,k)/8 for k in heads}
for j in range(6):
    a,b = (left,right) if j==0 else (whole,zero)
    for h in heads:
        for k in heads:
            scores_b4[j,h,k] = fixture_evidence(a,h)*fixture_evidence(b,k)/192
assert len(scores_b4)==100 and F(4,8)+F(96,192)==1
assert [k for k,v in scores_b4.items() if v==max(scores_b4.values())] == [(0,1,2)]
assert fixture_evidence(zero,1)==1 and sum([F(1,9)]*4+[F(5,9)])==1
assert 8*13*5==520

worlds, logical, physical = 4+32, 11, 10
micro, rename = 4*3*2*2, 4
jobs = worlds*physical+micro+rename
assert (worlds*logical, worlds*physical, micro, jobs)==(396,360,48,412)
assert jobs+24==436 and jobs+4==416 and 2*416+8==840
assert ((worlds*physical+rename)*8 + micro*2 + 8*60)==58*60+8
assert F((worlds*physical+rename)*64 + micro*8,1024)+1==F(193,8)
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
print("Reference arithmetic, B4 fixture, five-way exact bounds, resource ledger and ADR: pass")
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
