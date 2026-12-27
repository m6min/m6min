import json
import os
import re
import urllib.request

USERNAME = "m6min"
LIMIT = 4
README_PATH = "README.md"


def fetch_recent_repos():
    url = f"https://api.github.com/users/{USERNAME}/repos?sort=pushed&per_page=20&type=owner"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-readme-updater",
    }
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as resp:
        repos = json.loads(resp.read().decode("utf-8"))

    filtered = [
        r for r in repos
        if not r.get("fork")
        and not r.get("archived")
        and r.get("name", "").lower() != USERNAME.lower()
        and "showcase" in (r.get("topics") or [])
    ]
    return filtered[:LIMIT]


def build_section(repos):
    lines = []
    for r in repos:
        date = (r.get("pushed_at") or "")[:10]
        name = r["name"]
        url = r["html_url"]
        desc = (r.get("description") or "").strip()
        if desc:
            lines.append(f"- `{date}` · **[{name}]({url})** — {desc}")
        else:
            lines.append(f"- `{date}` · **[{name}]({url})**")
    return "\n".join(lines)


def main():
    repos = fetch_recent_repos()
    new_block = f"<!-- RECENT:START -->\n{build_section(repos)}\n<!-- RECENT:END -->"

    with open(README_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    updated = re.sub(
        r"<!-- RECENT:START -->.*?<!-- RECENT:END -->",
        new_block,
        content,
        flags=re.DOTALL,
    )

    if updated != content:
        with open(README_PATH, "w", encoding="utf-8") as f:
            f.write(updated)


if __name__ == "__main__":
    main()