"""Build the profile panel from the public calendar without account credentials."""
from datetime import date
from pathlib import Path
import re
from urllib.request import urlopen
import xml.etree.ElementTree as ET

with urlopen("https://github.com/users/Jagatees/contributions", timeout=30) as response:
    html = response.read().decode()
days = sorted(re.findall(r'data-date="([0-9-]+)"[^>]*data-level="([0-4])"[^>]*>\s*</td>\s*<tool-tip[^>]*>(No|[\d,]+) contribution', html))
if not 365 <= len(days) <= 371 or (date.fromisoformat(days[-1][0])-date.fromisoformat(days[0][0])).days != len(days)-1:
    raise ValueError("Incomplete GitHub calendar")
counts = [0 if n == "No" else int(n.replace(",", "")) for _, _, n in days]
stats = [(f"{sum(counts):,}", "Contributions"), (sum(bool(n) for n in counts), "Active days"), (max(counts), "Best day")]
svg = ['<svg xmlns:xlink="http://www.w3.org/1999/xlink" xmlns="http://www.w3.org/2000/svg" width="960" height="238" viewBox="0 0 960 238">',
       '<title>GitHub contributions for Jagatees</title><rect width="960" height="238" fill="#101035"/>',
       '<style>@media(prefers-reduced-motion:reduce){.snake{display:none}.cell{animation:none!important}}</style>',
       '<g font-family="monospace" fill="#fff5eb">']
for i, (value, label) in enumerate(stats):
    svg.append(f'<text x="{32+i*310}" y="43" font-size="29" font-weight="bold" fill="#73ffe1">{value}</text>')
    svg.append(f'<text x="{32+i*310}" y="67" font-size="17">{label}</text>')
svg.append(f'<text x="32" y="221" font-size="15" fill="#b298ff">{days[0][0]}  /  {days[-1][0]}</text></g>')
colors = ["#292652", "#534399", "#9465de", "#f484ae", "#ffcc83"]
points = []
for col in range((len(days)+6)//7):
    for row in (range(7) if col%2 == 0 else reversed(range(7))):
        index = col*7+row
        if index >= len(days):
            continue
        x, y = 32+17*col, 80+17*row
        points.append(f"{x},{y}")
        color = colors[int(days[index][1])]
        svg.append(f'<rect class="cell" x="{x}" y="{y}" width="14" height="14" rx="3" fill="{color}" style="animation:eat 32s {len(points)*0.08:.2f}s infinite"/>')
svg.append('<style>@keyframes eat{0%,6%{opacity:.12}8%,99.99%{opacity:1}}</style>')
path = "M"+" L".join(points)
duration = (len(points)-1)*.08
svg.append(f'<defs><path id="route" d="{path}"/></defs><g class="snake" fill="#73ffe1">')
for i in reversed(range(9)):
    eyes = '<path fill="#101035" d="M2 4h4v5H2zM9 4h4v5H9z"/>' if not i else ''
    svg.append(f'<g opacity="{1-i*.09:.2f}"><rect width="15" height="15" rx="4"/>{eyes}'
               f'<animateMotion begin="{i*.08:.2f}s" dur="32s" repeatCount="indefinite" calcMode="linear" keyPoints="0;1;1" keyTimes="0;{duration/32};1"><mpath xlink:href="#route"/></animateMotion></g>')
svg.append('</g></svg>')
output = "\n".join(svg)
ET.fromstring(output)
Path("activity.svg").write_text(output, encoding="utf8")
print(stats, days[-1][0])
