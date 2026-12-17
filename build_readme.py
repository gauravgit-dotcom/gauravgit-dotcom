"""Builds README.md (neofetch-style profile). Run: python build_readme.py"""
import json, os, urllib.request

USER = "gauravgit-dotcom"
PW, IW = 54, 56  # portrait width, info width

def dots(label, value, w=IW):
    gap = w - len(label) - len(value) - 2
    if gap < 2:
        raise ValueError(f'line too long: {label}: {value}')
    return f"{label} {'.' * max(gap, 2)} {value}"

def head(title, w=IW):
    t = f"{title} "
    return t + "─" * (w - len(t))

def info_lines(s):
    return [
        head(f"{USER}@github"),
        dots("OS", "macOS"),
        dots("Uptime", "19 years, 5 months, 5 days"),
        dots("Host", "B.Tech CSE Student"),
        dots("Kernel", "DSA Grinder (latest build)"),
        dots("IDE", "VS Code (latest)"),
        "",
        dots("Languages.Programming", "C++, Java, Python"),
        dots("Languages.Computer", "HTML, CSS, LaTeX"),
        dots("Languages.Real", "English, Hindi"),
        "",
        dots("Hobbies.Software", "LeetCode, CodeChef, AI Apps"),
        dots("Hobbies.Hardware", "Mechanical Keyboards, Mac Setup"),
        "",
        head("Contact"),
        dots("Email.Personal", "gk3759307@gmail.com"),
        dots("Email.Professional", "er.gauravsr@gmail.com"),
        dots("LinkedIn", "add-your-id"),
        dots("Discord", "add-your-id"),
        "",
        head("GitHub Stats"),
        dots("Repos", str(s["repos"])),
        dots("Commits", str(s["commits"])),
        dots("Stars", str(s["stars"])),
        dots("Followers", str(s["followers"])),
    ]

def build(stats, portrait_path="portrait.txt"):
    with open(portrait_path, encoding="utf-8") as f:
        art = f.read().split("\n")
    art = [l.ljust(PW) for l in art]
    info = info_lines(stats)
    top = max((len(art) - len(info)) // 2, 0)
    info = [""] * top + info
    n = max(len(art), len(info))
    art += [" " * PW] * (n - len(art))
    info += [""] * (n - len(info))
    rows = [(a + "   " + i).rstrip() for a, i in zip(art, info)]
    return "```\n" + "\n".join(rows) + "\n```\n"

def get(url):
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "readme-builder",
        **({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"} if os.environ.get("GITHUB_TOKEN") else {}),
    })
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

def fetch_stats(user=USER, fetch=get):
    u = fetch(f"https://api.github.com/users/{user}")
    repos, stars, page = [], 0, 1
    while True:
        batch = fetch(f"https://api.github.com/users/{user}/repos?per_page=100&page={page}")
        repos += batch
        if len(batch) < 100:
            break
        page += 1
    stars = sum(r.get("stargazers_count", 0) for r in repos)
    commits = fetch(f"https://api.github.com/search/commits?q=author:{user}&per_page=1").get("total_count", 0)
    return {"repos": u["public_repos"], "followers": u["followers"], "stars": stars, "commits": commits}

if __name__ == "__main__":
    try:
        stats = fetch_stats()
    except Exception as e:  # offline / rate-limited: keep a safe default
        print("Stats fetch failed, using zeros:", e)
        stats = {"repos": 0, "commits": 0, "stars": 0, "followers": 0}
    open("README.md", "w", encoding="utf-8").write(build(stats))
    print("README.md written")
