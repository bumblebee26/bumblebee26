"""Reads commit history from local clones and writes stats.json.  Usage: python3 collect.py <clones_dir>"""
import collections as C, datetime as dt, json, os, re, subprocess, sys

ROOT = sys.argv[1]
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
SINCE = dt.date(2026, 11, 7)   # projects with commits on or after this day count as current
WINDOW = 60                    # days shown in the daily chart
EXT = dict(py="Python", tf="Terraform", hcl="Terraform", sql="SQL", yml="YAML", yaml="YAML", html="HTML",
           js="JavaScript", ts="TypeScript", tsx="TypeScript", css="CSS", ipynb="Notebooks", sh="Shell")

def git(repo, *args):
    return subprocess.run(["git", "-C", f"{ROOT}/{repo}", *args], capture_output=True, text=True, check=True).stdout

def commits(repo):
    fmt = "--format=%at%x1f%an%x1f%(trailers:key=Co-authored-by,valueonly,separator=%x2C)%x1e"
    for rec in git(repo, "log", fmt).split("\x1e"):
        if rec.strip():
            at, author, trailers = rec.strip("\n").split("\x1f")
            if "[bot]" not in author:
                yield dt.datetime.fromtimestamp(int(at), IST), author + " " + trailers

years, days, hours, models, langs, repos = C.Counter(), C.defaultdict(lambda: [0, 0]), C.Counter(), C.Counter(), C.Counter(), {}
for repo in sorted(os.listdir(ROOT)):
    if subprocess.run(["git", "-C", f"{ROOT}/{repo}", "rev-parse", "-q", "--verify", "HEAD"], capture_output=True).returncode:
        continue               # empty repository
    log = list(commits(repo))
    years.update(t.year for t, _ in log)
    if not any(t.date() >= SINCE for t, _ in log):
        continue
    n = [0, 0]
    for t, who in log:
        ai = "claude" in who.lower()
        for bucket in (n, days[t.date().isoformat()]):
            bucket[0] += 1
            bucket[1] += ai
        hours[t.hour] += 1
        if ai:
            m = re.search(r"Claude ((?:Opus|Sonnet|Haiku|Fable) [\d.]+)", who)
            models[m[1] if m else "Not recorded"] += 1
    repos[repo] = n
    for line in git(repo, "ls-tree", "-r", "-l", "-z", "HEAD").split("\0"):
        if line:
            meta, path = line.split("\t", 1)
            lang, size = EXT.get(path.rsplit(".", 1)[-1]), meta.split()[3]
            if lang and size.isdigit() and not path.startswith("docs/"):
                langs[lang] += int(size)

today = dt.datetime.now(IST).date()
start = max(SINCE, today - dt.timedelta(WINDOW - 1))
best = run = 0
d = min(map(dt.date.fromisoformat, days))
while d <= today:
    run = run + 1 if d.isoformat() in days else 0
    best, d = max(best, run), d + dt.timedelta(1)
window = [(start + dt.timedelta(i)).isoformat() for i in range((today - start).days + 1)]
json.dump(dict(today=today.isoformat(), total=sum(n for n, _ in repos.values()), ai=sum(a for _, a in repos.values()),
               repos=sorted(([r, *n] for r, n in repos.items()), key=lambda r: -r[1])[:4],
               days=[[d, *days.get(d, (0, 0))] for d in window], streak=best, hour=hours.most_common(1)[0][0],
               models=models.most_common(4), langs=langs.most_common(), years=dict(sorted(years.items()))),
          open("stats.json", "w"), indent=1)
