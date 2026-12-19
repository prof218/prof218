#!/usr/bin/env python3
"""Refresh dynamic project and recent-commit sections in the profile README."""
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone

OWNER = os.getenv("GITHUB_REPOSITORY_OWNER", "prof218")
README_PATH = "README.md"
API = "https://api.github.com"
TOKEN = os.getenv("GITHUB_TOKEN", "")
HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "dynamic-github-profile-readme",
    "X-GitHub-Api-Version": "2022-11-28",
}
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"


def api_get(path):
    req = urllib.request.Request(API + path, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def short_date(value):
    if not value:
        return "date unknown"
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc).strftime("%Y-%m-%d")
    except ValueError:
        return value[:10]


def make_projects(repos):
    rows = [
        "| Repository | Description | Main language | Last updated |",
        "|---|---|---|---|",
    ]
    for repo in repos[:6]:
        name = repo["name"]
        url = repo["html_url"]
        description = (repo.get("description") or "Public repository").replace("|", "\\|").replace("\n", " ")
        if len(description) > 110:
            description = description[:107] + "..."
        language = repo.get("language") or "—"
        rows.append(f"| [{name}]({url}) | {description} | {language} | {short_date(repo.get('pushed_at'))} |")
    if not repos:
        return "_No public repositories returned by the GitHub API yet._"
    return "\n".join(rows)


def make_commits(repos):
    commits = []
    # Fetch commits from the most recently active public repositories.
    for repo in repos[:8]:
        try:
            data = api_get(f"/repos/{OWNER}/{repo['name']}/commits?per_page=4")
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as exc:
            print(f"Skipping commits for {repo['name']}: {exc}")
            continue
        for item in data:
            commit = item.get("commit", {})
            author = commit.get("author") or commit.get("committer") or {}
            message = (commit.get("message") or "Commit").splitlines()[0]
            message = message.replace("|", "\\|")
            if len(message) > 100:
                message = message[:97] + "..."
            commits.append({
                "date": author.get("date", ""),
                "repo": repo["name"],
                "message": message,
                "url": item.get("html_url", ""),
            })
    commits.sort(key=lambda x: x["date"], reverse=True)
    rows = ["| Date (UTC) | Repository | Commit |", "|---|---|---|"]
    for item in commits[:10]:
        rows.append(f"| {short_date(item['date'])} | [{item['repo']}](https://github.com/{OWNER}/{item['repo']}) | [ {item['message']} ]({item['url']}) |")
    return "\n".join(rows) if commits else "_No recent public commits found. Private repository activity is not shown._"


def replace_section(content, start, end, replacement):
    start_token = f"<!-- {start}:START -->"
    end_token = f"<!-- {end}:END -->"
    if start_token not in content or end_token not in content:
        raise RuntimeError(f"Missing README markers: {start_token} / {end_token}")
    before, rest = content.split(start_token, 1)
    _, after = rest.split(end_token, 1)
    return before + start_token + "\n" + replacement + "\n" + end_token + after


def main():
    repos = api_get(f"/users/{OWNER}/repos?type=public&sort=pushed&direction=desc&per_page=100")
    # Exclude forks and the profile README repository from the project list.
    repos = [r for r in repos if not r.get("fork") and r.get("name") != OWNER]
    with open(README_PATH, "r", encoding="utf-8") as file:
        content = file.read()
    content = replace_section(content, "PROFILE_PROJECTS", "PROFILE_PROJECTS", make_projects(repos))
    content = replace_section(content, "PROFILE_COMMITS", "PROFILE_COMMITS", make_commits(repos))
    with open(README_PATH, "w", encoding="utf-8") as file:
        file.write(content)
    print(f"Updated README with {min(len(repos), 6)} projects and recent commit data.")


if __name__ == "__main__":
    main()
