"""Generate light and dark isometric contribution charts from the existing snake calendar."""
import re
from pathlib import Path
from xml.etree import ElementTree as ET

source = Path("dist/github-contribution-grid-snake-dark.svg").read_text(encoding="utf-8")
levels = dict(re.findall(r"\.c\.(c[0-9a-z]+)\{fill:var\(--c([1-4])\)", source))
days = [(round((int(x)-2)/16), round((int(y)-2)/16), int(levels.get(cls, "0")))
        for cls,x,y in re.findall(r'<rect class="c(?: (c[0-9a-z]+))?" x="(\d+)" y="(\d+)"', source)]
if len(days) < 300 or (not any(d[2] for d in days) and levels):
    raise ValueError("Unexpected contribution calendar format")
if any(w<0 or w>54 or d<0 or d>6 for w,d,_ in days):
    raise ValueError("Unexpected calendar coordinates")

def chart(light):
    pal = ["#e2e9e3","#c2e2cc","#7cc49b","#32916b","#11654e"] if light else ["#1b2721","#244b38","#327957","#45b582","#8ce8be"]
    bg, fg, sub = ("#f7faf7","#233b31","#526b5f") if light else ("#0d1117","#edf4f0","#a7b9af")
    def points(coords):
        return " ".join(f"{x:.2f},{y:.2f}" for x,y in coords)
    shapes = []
    for w,d,l in sorted(days,key=lambda day:day[0]+day[1]):
        x,y = 38+w*15+d*6,124+w*.65-d*7
        h = 5+l*11 if l else 2
        faces = [[(x,y-h),(x+12,y-h+3),(x+12,y+3),(x,y)],
                 [(x+12,y-h+3),(x+17,y-h-3),(x+17,y-3),(x+12,y+3)],
                 [(x,y-h),(x+5,y-h-6),(x+17,y-h-3),(x+12,y-h+3)]]
        shapes.append(f'<g fill="{pal[l]}" stroke="{bg}" stroke-width=".5">'+"".join(f'<polygon opacity="{opacity}" points="{points(face)}"/>' for face,opacity in zip(faces,[.64,.8,1]))+"</g>")
    legend = "".join(f'<rect x="{395+i*16}" y="182" width="12" height="12" rx="2" fill="{color}"/>' for i,color in enumerate(pal))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 208" role="img" aria-label="3D contribution intensity chart"><rect width="900" height="208" rx="16" fill="{bg}"/><rect x="1" y="1" width="898" height="206" rx="15" fill="none" stroke="{pal[3]}"/><g font-family="system-ui,sans-serif"><text x="24" y="29" fill="{fg}" font-size="19" font-weight="700">CONTRIBUTION CITY / 3D</text><text x="24" y="48" fill="{sub}" font-size="11">GitHub contribution intensity · same data as the generated snake calendar</text>{"".join(shapes)}<text x="24" y="191" fill="{sub}" font-size="11">Older</text><text x="830" y="191" fill="{sub}" font-size="11">Recent</text>{legend}</g></svg>'

for mode in ("dark","light"):
    svg = chart(mode=="light")
    ET.fromstring(svg)
    Path(f"dist/contribution-city-{mode}.svg").write_text(svg,encoding="utf-8")
    Path(f"dist/contribution-city-emerald-v3-{mode}.svg").write_text(svg,encoding="utf-8")
print(f"Generated two 3D charts from {len(days)} calendar cells.")
