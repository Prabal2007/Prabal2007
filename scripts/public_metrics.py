"""Aggregate public GitHub activity and language bytes for the profile."""

import json
from collections import Counter
from urllib.parse import quote, urlencode

API = "https://api.github.com"
PAGE_SIZE = 100


def _public_repositories(fetch, login):
    repositories = {}
    for page in range(1, 101):
        params = urlencode({"type": "owner", "per_page": PAGE_SIZE, "page": page})
        rows = json.loads(fetch(f"{API}/users/{quote(login, safe='')}/repos?{params}"))
        if not isinstance(rows, list):
            raise TypeError("Unexpected public repository response")
        for repo in rows:
            if (
                not repo["private"]
                and repo["owner"]["login"].casefold() == login.casefold()
            ):
                repositories[repo["id"]] = repo
        if len(rows) < PAGE_SIZE:
            return list(repositories.values())
    raise ValueError("Public repository pagination limit exceeded")


def public_merges(fetch, login):
    """Load all external merged PRs within GitHub's 1,000-result search limit."""
    results = {}
    for page in range(1, 11):
        params = urlencode(
            {
                "q": f"author:{login} is:pr is:merged is:public -user:{login}",
                "sort": "updated",
                "order": "desc",
                "per_page": PAGE_SIZE,
                "page": page,
            }
        )
        data = json.loads(fetch(f"{API}/search/issues?{params}"))
        if data["incomplete_results"] or data["total_count"] > 1000:
            raise ValueError("Incomplete public pull request search")
        for item in data["items"]:
            if not item["pull_request"]["merged_at"]:
                raise ValueError("Expected a merged pull request")
            results[item["id"]] = item
        if len(results) == data["total_count"]:
            return list(results.values())
        if len(data["items"]) < PAGE_SIZE:
            break
    raise ValueError("Incomplete public pull request pagination")


def load_metrics(fetch, login):
    """Count public repositories and external merges, excluding profile art from code."""
    repositories = _public_repositories(fetch, login)
    originals = [repo for repo in repositories if not repo["fork"]]
    languages = Counter()
    for repo in originals:
        if repo["name"].casefold() == login.casefold():
            continue
        name = quote(repo["full_name"], safe="/")
        counts = json.loads(fetch(f"{API}/repos/{name}/languages"))
        if not isinstance(counts, dict) or any(
            type(size) is not int or size < 0 for size in counts.values()
        ):
            raise ValueError("Invalid public language byte counts")
        languages.update(counts)

    merged = public_merges(fetch, login)
    return {
        "repos": len(repositories),
        "pull_requests": merged,
        "merged": len(merged),
        "collaborators": len({pr["repository_url"].casefold() for pr in merged}),
        "languages": languages.most_common(),
    }
