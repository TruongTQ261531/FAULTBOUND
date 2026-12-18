"""Bounded, read-only retrieval checks. No credentials or raw archives in reports."""

import concurrent.futures, hashlib, io, json, tarfile
from pathlib import Path
import urllib.request as u
import urllib.parse as url
from f04c.transplant import SRC, REV

dest = Path("results/F04_D")
entries = {
    r["path"]: r for r in json.load(open("results/F04_C/join.json")) if "lfs" in r
}
assert len(entries) == 88


def fetch(link):
    try:
        with u.urlopen(link, timeout=60) as r:
            data = r.read(128 * 1024**2)
        obj = dict(url=link, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
        if "api.github.com" in link:
            d = json.loads(data)
            if "/search/" in link:
                obj.update(
                    total=d["total_count"],
                    hits=[i["full_name"] for i in d["items"][:10]],
                )
            elif isinstance(d, list):
                obj.update(
                    count=len(d),
                    names=[r.get("full_name", r.get("tag_name")) for r in d[:10]],
                )
            elif "tree" in d:
                obj.update(
                    commit=d["sha"],
                    examples=[
                        r["path"] for r in d["tree"] if "closure" in r["path"].lower()
                    ][:6],
                )
        if "codeload.github.com" in link:
            found = packed = pointers = 0
            with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as t:
                for m in t:
                    key = m.name.partition("/")[2]
                    if key not in entries:
                        continue
                    found += 1
                    raw = t.extractfile(m).read()
                    oid = entries[key]["lfs"]
                    if oid.encode() in raw and raw.startswith(
                        b"version https://git-lfs"
                    ):
                        pointers += 1
                    if hashlib.sha256(raw).hexdigest() == oid:
                        packed += 1
            obj.update(members=found, matched=packed, pointers=pointers)
        return obj
    except Exception as e:
        return dict(url=link, error=str(e))


if __name__ == "__main__":
    links = [
        f"https://api.github.com/repos/{SRC}/{s}" for s in ["forks", "releases", "tags"]
    ]
    links.extend(
        [
            f"https://codeload.github.com/{SRC}/tar.gz/{REV}",
            f"https://media.githubusercontent.com/media/{SRC}/{REV}/closure/closure_10.tar.bz2",
            f"https://raw.githubusercontent.com/{SRC}/{REV}/closure/closure_10.tar.bz2",
            "https://api.github.com/repos/coinse/Defects4J-multifault/releases",
            "https://api.github.com/repos/coinse/Defects4J-multifault/git/trees/1c7e7b1615eb5ed4b2b20a43173bdc3c8caa05a1?recursive=1",
            "https://zenodo.org/api/records?q=d4j_multi_sfl",
            "https://api.openalex.org/works?search=coloring%20vertex%20cover",
            "https://api.crossref.org/works?query=chromatic%20number%20vertex%20cover",
            "https://arxiv.org/abs/1104.3892",
            "https://drops.dagstuhl.de/",
            "https://dblp.org/search/publ/api?q=weighted%20coloring",
        ]
    )
    queries = [
        "d4j_multi_sfl fork:true",
        '"d4j_multi_sfl" in:readme',
        "flitsr in:name",
        '"multi-fault" "Closure" "GZoltar" in:readme',
        '"Chromatic Number" "vertex cover" "ETH" in:readme',
        '"slightly superexponential" in:readme',
        '"parameterized algorithms" coloring in:readme',
        '"rank-based" treewidth connectivity in:readme',
        '"representative sets" "matroid" in:readme',
        '"min-sum coloring" in:readme',
        '"subset convolution" "max-plus" in:readme',
        '"weighted vertex coloring" in:readme',
        '"graph-restricted" "coalition" in:readme',
        '"chromatic number" "vertex cover" "kernel" in:readme',
        '"robust ranking" "partial" in:readme',
        '"fault mapping" "APFD" in:readme',
    ]
    links.extend(
        "https://api.github.com/search/repositories?q=" + url.quote(q) + "&per_page=10"
        for q in queries
    )
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        vals = list(pool.map(fetch, links))
    (dest / "access.json").write_text(json.dumps(vals, indent=2) + "\n")
