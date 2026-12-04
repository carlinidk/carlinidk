
import os
import json
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from html import escape
from pathlib import Path

USERNAME = "carlinidk"
API = "https://api.github.com"

headers = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "Carlinidk-Arcade"
}

if os.getenv("GITHUB_TOKEN"):
    headers["Authorization"] = (
        "Bearer " + os.environ["GITHUB_TOKEN"]
    )

def fetch(endpoint):
    request = urllib.request.Request(
        API + endpoint, headers=headers
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)

user = fetch(f"/users/{USERNAME}")

repos = []
page = 1

while True:
    batch = fetch(
        f"/users/{USERNAME}/repos?per_page=100&page={page}"
    )
    repos.extend(batch)
    if len(batch) < 100:
        break
    page += 1

stars = sum(r["stargazers_count"] for r in repos)
forks = sum(r["forks_count"] for r in repos)

languages = Counter(
    r["language"] for r in repos
    if r["language"] and not r["fork"]
)

total = sum(languages.values())

svg = '''<svg xmlns="http://www.w3.org/2000/svg"
width="800" height="460" viewBox="0 0 800 460">
<rect width="800" height="460" rx="12" fill="#10101e"/>
<rect x="8" y="8" width="784" height="444"
rx="8" fill="none" stroke="#684196" stroke-width="2"/>
<g font-family="monospace">
<text x="32" y="48" font-size="23"
font-weight="bold" fill="#d8b4fe">PLAYER STATS</text>
<circle cx="695" cy="40" r="5" fill="#67e8f9">
<animate attributeName="opacity" values="1;0.2;1"
dur="2s" repeatCount="indefinite"/>
</circle>
<text x="708" y="45" font-size="13"
fill="#67e8f9">ONLINE</text>
'''

stats = [
    ("PUBLIC REPOS", len(repos), "#c084fc"),
    ("STARS EARNED", stars, "#facc15"),
    ("FOLLOWERS", user["followers"], "#67e8f9"),
    ("REPO FORKS", forks, "#86efac")
]

for i, (label, value, color) in enumerate(stats):
    x = 32 + (i % 2) * 376
    y = 70 + (i // 2) * 92

    svg += f'''
    <rect x="{x}" y="{y}" width="360" height="80"
    rx="5" fill="#1b172b" stroke="#493460"/>
    <text x="{x+18}" y="{y+36}" font-size="28"
    font-weight="bold" fill="{color}">{value}</text>
    <text x="{x+18}" y="{y+61}" font-size="12"
    fill="#a9a0bd">{label}</text>
    '''

svg += '''
<text x="32" y="280" font-size="16"
fill="#c084fc">PRIMARY LANGUAGES</text>
'''

colors = ["#c084fc", "#67e8f9", "#facc15", "#86efac"]

for i, (name, count) in enumerate(languages.most_common(4)):
    percentage = count / total * 100
    y = 305 + i * 29
    color = colors[i]

    svg += f'''
    <text x="32" y="{y+10}" font-size="13"
    fill="#e2e8f0">{escape(name[:20])}</text>
    <rect x="205" y="{y}" width="490" height="12"
    rx="2" fill="#30253f"/>
    <rect x="205" y="{y}" width="{490*percentage/100}"
    height="12" rx="2" fill="{color}"/>
    <text x="713" y="{y+10}" font-size="12"
    fill="{color}">{percentage:.0f}%</text>
    '''

updated = datetime.now(timezone.utc).strftime("%Y-%m-%d")

svg += f'''
<text x="400" y="435" text-anchor="middle"
font-size="10" fill="#67e8f9">
GITHUB DATA SYNC / {updated} UTC
</text>
</g></svg>
'''

Path("player-stats.svg").write_text(svg, encoding="utf-8")
print("Player statistics generated successfully.")
