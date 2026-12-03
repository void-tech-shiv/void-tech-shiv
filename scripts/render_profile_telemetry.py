"""Daily public GitHub metrics in a theme-matched, self-contained SVG."""
import json
import os
import re
from collections import Counter
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

USER = "void-tech-shiv"
headers = {"Accept": "application/vnd.github+json", "User-Agent": "void-profile-telemetry"}
if os.environ.get("GH_TOKEN"):
    headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]

def get(path):
    with urlopen(Request("https://api.github.com" + path, headers=headers), timeout=30) as response:
        return json.load(response)

repos = []
for page in range(1, 101):
    batch = get(f"/users/{USER}/repos?type=owner&per_page=100&page={page}")
    repos.extend(r for r in batch if not r.get("private") and r.get("visibility", "public") == "public")
    if len(batch) < 100:
        break
else:
    raise RuntimeError("Repository pagination limit exceeded")
langs = Counter(r["language"] for r in repos if r.get("language"))
source = Path("dist/github-contribution-grid-snake-dark.svg").read_text(encoding="utf-8")
classes = set(re.findall(r"\.c\.(c[0-9a-z]+)\{fill:var\(--c[1-4]\)", source))
cells = re.findall(r'<rect class="c(?: (c[0-9a-z]+))?" x="\d+" y="\d+"', source)
if len(cells) < 300:
    raise ValueError("Unexpected calendar format")
active = sum(cls in classes for cls in cells)
stats = [("PUBLIC REPOS", len(repos)), ("REPO STARS", sum(r.get("stargazers_count",0) for r in repos)),
         ("REPO FORKS", sum(r.get("forks_count",0) for r in repos)), ("ACTIVE DAYS", active)]

def render(light):
    bg, panel, edge, text, muted, accent, bar = ("#ffffff","#f6f8fa","#d0d7de","#24292f","#44525e","#11654e","#21835e") if light else ("#0d1117","#161b22","#30363d","#f0f6fc","#b1bac4","#a7f3d0","#34d399")
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 306" role="img" aria-label="Public GitHub metrics and repository language distribution"><rect width="960" height="306" rx="16" fill="{bg}"/><rect x="1" y="1" width="958" height="304" rx="15" fill="none" stroke="{edge}"/><g font-family="system-ui,sans-serif" fill="{text}"><text x="24" y="31" font-size="20" font-weight="700">GITHUB TELEMETRY</text><text x="936" y="30" text-anchor="end" font-size="12" fill="{muted}">UTC {datetime.now(timezone.utc):%Y-%m-%d}</text>']
    palette = ["#0969da","#9a6700","#8250df","#116329","#bc4c00","#096b72"] if light else ["#58a6ff","#f2cc60","#bc8cff","#56d364","#ff9b50","#56d4dd"]
    for i,(label,value) in enumerate(stats):
        accent = bar = palette[i]
        x=24+i*231
        parts.append(f'<rect x="{x}" y="48" width="219" height="83" rx="10" fill="{panel}" stroke="{edge}"/><rect x="{x+12}" y="62" width="3" height="52" rx="1.5" fill="{bar}"/><text x="{x+25}" y="74" font-size="12" font-weight="600" fill="{muted}">{label}</text><text x="{x+24}" y="110" font-size="31" font-weight="750" fill="{accent}">{value:,}</text>')
    parts.append(f'<text x="24" y="163" font-size="15" font-weight="700">Primary languages by public repository count</text>')
    total=sum(langs.values())
    for i,(name,count) in enumerate(langs.most_common(6)):
        x=24+(i//3)*468
        y=184+(i%3)*34
        width=250*count/max(total,1)
        bar = palette[i % len(palette)]
        parts.append(f'<text x="{x}" y="{y+12}" font-size="13">{escape(name)}</text><rect x="{x+116}" y="{y}" width="250" height="12" rx="6" fill="{panel}" stroke="{edge}"/><rect x="{x+116}" y="{y}" width="{width:.1f}" height="12" rx="6" fill="{bar}"/><text x="{x+420}" y="{y+12}" text-anchor="end" font-size="13" fill="{muted}">{count}</text>')
    parts.append(f'<text x="24" y="289" font-size="11" fill="{muted}">Public repositories only · active days from contribution calendar</text></g></svg>')
    return "".join(parts)

for mode in ("dark","light"):
    svg=render(mode=="light")
    ET.fromstring(svg)
    Path(f"dist/telemetry-rgb-v4-{mode}.svg").write_text(svg,encoding="utf-8")
print(f"Telemetry rendered for {len(repos)} public repositories and {active} active days.")
