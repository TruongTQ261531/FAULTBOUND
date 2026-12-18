"""Post-outcome provenance audit. Only save links, labels and content digests."""

from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
import gzip, hashlib, json, re, sys
import urllib.request
from .history import DATA, git


def refs(text, repo):
    text = text.replace("https://github.com/" + repo + "/issues/", "#").replace(
        repo + "#", "#"
    )
    return list(dict.fromkeys(map(int, re.findall(r"(?<![\w/])#(\d+)\b", text))))[:10]


@lru_cache(None)
def get(url):
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            return json.load(response)
    except OSError as e:
        return {"error": str(e)}


def audit(root, out):
    heads = json.loads((DATA / "histories.json").read_text())
    cases = {}
    jobs = {}
    with gzip.open(DATA / "runs.json.gz") as f:
        for r in json.load(f):
            if (
                r["status"] != "eligible"
                or not r["strict"]
                or r["secondary"]
                or r["project"] in ("pycodestyle", "pyflakes")
                or r["provenance"] != "historical"
            ):
                continue
            repo = next(h for h in heads if h.split("/")[1] == r["project"])
            cases[r["case"]] = [r["A"], r["B"]]
            for k in ("A", "B"):
                jobs[r[k]] = repo
    assert len(cases) == 13

    def inspect(sha):
        repo = jobs[sha]
        msg = git(root / repo.split("/")[1], "show", "-s", "--format=%B", sha).decode()
        base = "https://api.github.com/repos/" + repo
        endpoint = base + "/commits/" + sha + "/pulls"
        associated = get(endpoint)
        row = dict(project=repo, associated=endpoint, records={})
        numbers = refs(msg, repo)
        if isinstance(associated, list):
            numbers += [p["number"] for p in associated]
        else:
            row["association_error"] = associated["error"]

        def record(number, follow):
            if str(number) in row["records"]:
                return
            uri = base + "/issues/" + str(number)
            obj = get(uri)
            if "error" in obj:
                row["records"][str(number)] = dict(url=uri, error=obj["error"])
                return
            is_pr = "pull_request" in obj
            body = obj.get("body") or ""
            row["records"][str(number)] = dict(
                url=obj["html_url"],
                pull=is_pr,
                title=obj["title"],
                labels=[x["name"] for x in obj["labels"]],
                body_sha256=hashlib.sha256(body.encode()).hexdigest(),
            )
            if not is_pr:
                print(
                    repo,
                    number,
                    obj["title"],
                    str(body.replace("\n", " ").replace("\r", " "))[:255],
                    flush=True,
                )
            if follow and is_pr:
                for n in refs(body, repo):
                    record(n, False)

        for n in numbers:
            record(n, True)
        return row

    with ThreadPoolExecutor(4) as pool:
        patches = dict(zip(jobs, pool.map(inspect, jobs)))
    out.write_text(json.dumps(dict(cases=cases, patches=patches), indent=2) + "\n")


if __name__ == "__main__":
    audit(*map(Path, sys.argv[1:]))
