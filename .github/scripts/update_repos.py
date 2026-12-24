import os
import re
import urllib.request
import json
from datetime import datetime

USERNAME = "devchowdary"
README_PATH = "README.md"
START_MARKER = "<!-- LEAST_RECENT_REPOS:START -->"
END_MARKER = "<!-- LEAST_RECENT_REPOS:END -->"

def fetch_least_recent_repos(username, count=3):
    url = f"https://api.github.com/users/{username}/repos?per_page=100&type=owner"
    headers = {"Accept": "application/vnd.github.v3+json"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as resp:
        repos = json.loads(resp.read().decode())

    # Exclude the profile README repo itself and forks
    filtered = [
        r for r in repos
        if r["name"].lower() != username.lower() and not r.get("fork", False)
    ]

    # Sort ascending by pushed_at (least recent first)
    filtered.sort(key=lambda r: r.get("pushed_at", ""))
    return filtered[:count]

def build_table_html(repos):
    if not repos:
        return "<p align=\"center\">No public repositories found.</p>"

    cells = []
    for repo in repos:
        name = repo["name"]
        html_url = repo["html_url"]
        desc = repo.get("description") or "No description provided."
        if len(desc) > 90:
            desc = desc[:87] + "..."
        lang = repo.get("language") or "N/A"
        pushed = repo.get("pushed_at", "")
        date_str = datetime.strptime(pushed, "%Y-%m-%dT%H:%M:%SZ").strftime("%b %d, %Y") if pushed else "Unknown"

        cell = f"""    <td align="center" valign="top" width="33%">
      <a href="{html_url}"><strong>{name}</strong></a><br/><br/>
      <sub>{desc}</sub><br/><br/>
      <sub><code>{lang}</code> • Last pushed: {date_str}</sub>
    </td>"""
        cells.append(cell)

    return "<table>\n  <tr>\n" + "\n".join(cells) + "\n  </tr>\n</table>"

def update_readme(new_content):
    with open(README_PATH, "r", encoding="utf-8") as f:
        readme = f.read()

    pattern = re.compile(
        rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}",
        re.DOTALL,
    )
    replacement = f"{START_MARKER}\n{new_content}\n{END_MARKER}"

    updated, count = pattern.subn(replacement, readme)
    if count == 0:
        raise ValueError("Markers not found in README.md")

    if updated != readme:
        with open(README_PATH, "w", encoding="utf-8") as f:
            f.write(updated)
        print("README.md updated.")
    else:
        print("No changes needed.")

if __name__ == "__main__":
    repos = fetch_least_recent_repos(USERNAME, count=3)
    table_html = build_table_html(repos)
    update_readme(table_html)
