import json
import os
import urllib.request

username = os.environ["USERNAME"]
token = os.environ["GH_TOKEN"]
headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json",
    "User-Agent": "github-stats-svg",
}


def fetch(url):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


user = fetch(f"https://api.github.com/users/{username}")
repos = fetch(f"https://api.github.com/users/{username}/repos?per_page=100&type=owner")

public_repos = user.get("public_repos", 0)
total_stars = sum(r.get("stargazers_count", 0) for r in repos if not r.get("fork"))

lang_counts = {}
for r in repos:
    lang = r.get("language")
    if lang:
        lang_counts[lang] = lang_counts.get(lang, 0) + 1
top_langs = sorted(lang_counts.items(), key=lambda x: x[1], reverse=True)[:4]
top_langs_str = ", ".join(k for k, _ in top_langs) if top_langs else "N/A"

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 165" width="100%" height="100%">
  <style>
    .title {{ font-family: 'Courier New', Consolas, monospace; font-size: 14px; font-weight: bold; fill: #7aa2f7; }}
    .key {{ font-family: 'Courier New', Consolas, monospace; font-size: 11.5px; font-weight: bold; fill: #bb9af7; }}
    .val {{ font-family: 'Courier New', Consolas, monospace; font-size: 11.5px; fill: #c0caf5; }}
    .muted {{ font-family: 'Courier New', Consolas, monospace; font-size: 10px; fill: #565f89; }}
  </style>
  <rect x="0" y="0" width="800" height="165" rx="12" fill="#0d1117" stroke="#30363d" stroke-width="2" />
  <rect x="0" y="0" width="800" height="30" rx="12" fill="#161b22" />
  <rect x="0" y="18" width="800" height="12" fill="#161b22" />
  <line x1="0" y1="30" x2="800" y2="30" stroke="#30363d" stroke-width="1" />
  <circle cx="20" cy="15" r="5" fill="#ff5f56" />
  <circle cx="38" cy="15" r="5" fill="#ffbd2e" />
  <circle cx="56" cy="15" r="5" fill="#27c93f" />
  <text x="400" y="19" text-anchor="middle" class="muted">{username}@github ~ $ ./stats --cached</text>

  <text x="28" y="60" class="title">LIVE_STATS // {username}</text>
  <line x1="28" y1="70" x2="772" y2="70" stroke="#21262d" stroke-width="1" />

  <text x="28" y="98" class="key">Public Repos:</text>  <text x="135" y="98" class="val">{public_repos}</text>
  <text x="28" y="122" class="key">Total Stars:</text>   <text x="135" y="122" class="val">{total_stars}</text>

  <text x="310" y="98" class="key">Top Languages:</text>
  <text x="310" y="122" class="val">{top_langs_str}</text>

  <text x="28" y="150" class="muted">Auto-updated daily via GitHub Actions (zero external downtime)</text>
</svg>'''

with open("stats.svg", "w", encoding="utf-8") as f:
    f.write(svg)
