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
top_langs = sorted(lang_counts.items(), key=lambda x: x[1], reverse=True)[:3]
top_langs_str = ", ".join(k for k, _ in top_langs) if top_langs else "N/A"

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 132" width="100%" height="100%">
  <style>
    .mono {{ font-family: 'Fira Code', 'JetBrains Mono', 'Courier New', monospace; font-size: 13.5px; }}
    .path {{ fill: #7dcfff; font-weight: 600; }}
    .cmd {{ fill: #9ece6a; }}
    .dir {{ fill: #7aa2f7; font-weight: 500; }}
    .file {{ fill: #c0caf5; }}
    .muted {{ fill: #565f89; font-size: 11px; }}
  </style>

  <!-- Pure dark background (no window frame, no dots) -->
  <rect x="0" y="0" width="800" height="132" rx="8" fill="#0d1117" />

  <!-- Prompt breadcrumb: ubuntu icon + home icon + ~ -->
  <circle cx="24" cy="24" r="5.5" fill="none" stroke="#c0caf5" stroke-width="1.3" />
  <circle cx="24" cy="18.5" r="1.4" fill="#c0caf5" />
  <circle cx="19.3" cy="26.8" r="1.4" fill="#c0caf5" />
  <circle cx="28.7" cy="26.8" r="1.4" fill="#c0caf5" />

  <path d="M44 25 L50 19 L56 25 L54.5 25 L54.5 29.5 L51.2 29.5 L51.2 26.2 L48.8 26.2 L48.8 29.5 L45.5 29.5 L45.5 25 Z" fill="#7dcfff" />
  <text x="68" y="29" class="mono path">~/{username}/stats</text>

  <!-- Command line: > ls -lh -->
  <path d="M18 46 L26 53 L18 60" fill="none" stroke="#73daca" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" />
  <text x="36" y="58" class="mono cmd">ls -lh</text>

  <!-- Column 1 -->
  <path d="M18 76 L24 76 L26 78.5 L34 78.5 L34 88 L18 88 Z" fill="#7aa2f7" />
  <text x="44" y="87" class="mono dir">public_repos/</text>
  <text x="172" y="87" class="mono file">{public_repos}</text>

  <path d="M20 99 L29 99 L33 103 L33 113 L20 113 Z" fill="#c0caf5" />
  <text x="44" y="111" class="mono file">total_stars.log</text>
  <text x="172" y="111" class="mono dir">{total_stars}</text>

  <!-- Column 2 -->
  <path d="M270 76 L276 76 L278 78.5 L286 78.5 L286 88 L270 88 Z" fill="#7aa2f7" />
  <text x="296" y="87" class="mono dir">top_languages/</text>
  <text x="435" y="87" class="mono file">{top_langs_str}</text>

  <path d="M272 99 L281 99 L285 103 L285 113 L272 113 Z" fill="#c0caf5" />
  <text x="296" y="111" class="mono file">auto_sync.status</text>
  <text x="450" y="111" class="mono muted">daily via github actions</text>
</svg>'''

with open("stats.svg", "w", encoding="utf-8") as f:
    f.write(svg)

# Update terminal.svg using the exact same fetched stats
with open("terminal.template.svg", "r", encoding="utf-8") as f:
    terminal_svg = f.read()

terminal_svg = (
    terminal_svg
    .replace("{{PUBLIC_REPOS}}", str(public_repos))
    .replace("{{TOTAL_STARS}}", str(total_stars))
)

with open("terminal.svg", "w", encoding="utf-8") as f:
    f.write(terminal_svg)
