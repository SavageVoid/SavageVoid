"""Fetch live profile data from the GitHub GraphQL API into data/live.json.

Standard library only. Reads GH_TOKEN (falls back to GITHUB_TOKEN).
With a personal access token that has `read:user` and `repo` scope, private
commits are counted in the commit total; with the default Actions token they
still appear in the contribution calendar when "Private contributions" is
enabled on the profile.
"""

import datetime as dt
import json
import os
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROFILE = json.loads((ROOT / "data" / "profile.json").read_text(encoding="utf-8"))
LOGIN = PROFILE["login"]
BOT_PREFIXES = ("chore(profile)", "Merge ", "Generated ")

QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    followers { totalCount }
    pullRequests { totalCount }
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
        defaultBranchRef {
          target {
            ... on Commit {
              history(first: 4) { nodes { messageHeadline committedDate } }
            }
          }
        }
      }
    }
  }
}
"""


def graphql(token, variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": f"{LOGIN}-profile"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        payload = json.load(resp)
    if payload.get("errors"):
        raise SystemExit(f"GraphQL errors: {payload['errors']}")
    return payload["data"]["user"]


def streaks(days):
    """Return (current, best) streaks from an ordered list of (date, count)."""
    best = run = 0
    for _, count in days:
        run = run + 1 if count > 0 else 0
        best = max(best, run)
    current = 0
    seq = list(days)
    if seq and seq[-1][1] == 0:  # today not started yet: count from yesterday
        seq = seq[:-1]
    for _, count in reversed(seq):
        if count == 0:
            break
        current += 1
    return current, best


def main():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("Set GH_TOKEN or GITHUB_TOKEN")
    now = dt.datetime.now(dt.timezone.utc)
    user = graphql(token, {
        "login": LOGIN,
        "from": (now - dt.timedelta(days=364)).strftime("%Y-%m-%dT00:00:00Z"),
        "to": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
    })

    cc = user["contributionsCollection"]
    days = [(d["date"], d["contributionCount"])
            for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    current, best = streaks(days)
    year = str(now.year)

    repos = [r for r in user["repositories"]["nodes"] if r["name"].lower() != LOGIN.lower()]
    lang = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            name, color = e["node"]["name"], e["node"]["color"] or "#8b949e"
            lang.setdefault(name, [name, color, 0])[2] += e["size"]

    commits = []
    for r in repos[:4]:
        target = (r.get("defaultBranchRef") or {}).get("target") or {}
        for c in (target.get("history") or {}).get("nodes", []):
            if not c["messageHeadline"].startswith(BOT_PREFIXES):
                commits.append((c["committedDate"], r["name"], c["messageHeadline"]))
    commits.sort(reverse=True)

    live = {
        "seed": False,
        "updated": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "followers": user["followers"]["totalCount"],
        "public_repos": user["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos),
        "pull_requests": user["pullRequests"]["totalCount"],
        "commits_12mo": cc["totalCommitContributions"],
        "contributions_year": sum(c for d, c in days if d.startswith(year)),
        "best_streak": best,
        "current_streak": current,
        "days": {d: c for d, c in days if c},
        "repo_stars": {r["name"]: r["stargazerCount"] for r in repos},
        "languages": sorted(lang.values(), key=lambda x: -x[2])[:8],
        "recent_commits": [[name, msg] for _, name, msg in commits[:8]],
        "now_repo": repos[0]["name"] if repos else "",
    }
    (ROOT / "data" / "live.json").write_text(json.dumps(live, indent=2) + "\n", encoding="utf-8")
    print(f"live.json updated: {live['contributions_year']} contributions this year, "
          f"best streak {best}, {len(commits)} recent commits")


if __name__ == "__main__":
    main()
