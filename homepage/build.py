#!/usr/bin/env python3
"""Keeps the homepage up to date.

Reads the toolkits, draws the pictures in assets/ and fills in the parts of README.md that stand
between <!-- name --> and <!-- /name -->. The rest of README.md is never touched.

    python3 homepage/build.py             gets the newest toolkits from GitHub
    python3 homepage/build.py --from ..   uses the copies in that folder, for a look before publishing
"""
import argparse
import collections
import html
import json
import os
import re
import subprocess
import tempfile

import pictures

OWNER = "JMGResearch"
TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# One entry for each card. "version" is the file with the version number and how it is written there.
TOOLKITS = [
    {
        "repo": "thor-triage",
        "name": "thor-triage",
        "icon": "pc",
        "for": "A PC",
        "what": "Looks for signs of a break-in on Windows and Linux PCs",
        "runs": "Linux, Windows",
        "version": ("linux-triage.py", r'^VERSION = "([\d.]+)"'),
        "tests": "thor-triage.yml",
    },
    {
        "repo": "mobile-forensics",
        "name": "mobile-forensics",
        "icon": "phone",
        "for": "A phone",
        "what": "Collects evidence from Android phones and iPhones and ranks what looks like spyware",
        "runs": "Linux",
        "version": ("mfa/__init__.py", r'^VERSION = "([\d.]+)"'),
        "tests": "mobile-forensics.yml",
    },
    {
        "repo": "sophos-xgs-forensics",
        "name": "sophos-xgs-forensics",
        "icon": "wall",
        "for": "A Sophos firewall",
        "what": "Collects evidence from XGS firewalls and ranks what looks like a backdoor or a rootkit",
        "runs": "Linux",
        "version": ("xfa/__init__.py", r'^VERSION = "([\d.]+)"'),
        "tests": "xgs-forensics.yml",
    },
    {
        "repo": "Wipedeploy",
        "name": "WipeDeploy",
        "icon": "disk",
        "for": "A drive",
        "what": "Images, scans and wipes drives to NIST 800-88 with a certificate, then installs Windows",
        "runs": "starts from a USB stick",
        "version": ("lib_common.sh", r'^readonly WIPEDEPLOY_VERSION="([\d.]+)"'),
        "tests": "tests.yml",
    },
]

NOT_OURS = ("tools/me_cleaner/",)  # comes with WipeDeploy, but somebody else wrote it
LANGUAGES = {".py": "Python", ".sh": "Shell", ".bash": "Shell", ".bats": "Shell", ".ps1": "PowerShell",
             ".yar": "YARA", ".cmd": "Batch", ".bat": "Batch"}
TESTS = {".bats": r"^@test ", ".py": r"^\s+def test_", ".ps1": r"^(?!function ).*\bTest-That ['\"]"}
RULE = r"^\s*(?:(?:private|global)\s+)*rule\s+\w+"


# -------------------------------------------------------------------------------- reading the toolkits

def git(folder, *command):
    return subprocess.run(["git", "-C", folder, *command], check=True, capture_output=True, encoding="utf-8").stdout


def fetch(folder):
    for kit in TOOLKITS:
        subprocess.run(["git", "clone", "--quiet", "--single-branch",
                        f'https://github.com/{OWNER}/{kit["repo"]}', os.path.join(folder, kit["repo"])], check=True)


def read(folder, path):
    with open(os.path.join(folder, path), encoding="utf-8", errors="replace") as file:
        return file.read()


def version_of(kit, folder):
    path, pattern = kit["version"]
    match = re.search(pattern, read(folder, path), re.MULTILINE)
    if not match:
        raise ValueError(f'No version number in {kit["repo"]}/{path}. Has it moved? See TOOLKITS in build.py.')
    return match[1]


def news_of(folder):
    """The two newest commits that name a version, such as "Thor Triage 2.3.2: all scripts show the same version"."""
    found = []
    for line in git(folder, "log", "--format=%at%x09%as%x09%H%x09%s").splitlines():
        seconds, day, commit, subject = line.split("\t", 3)
        match = re.fullmatch(r"(.*?\d+(?:\.\d+)+)(?::\s+(.+))?", subject)
        if match:
            found.append({"time": int(seconds), "day": day, "commit": commit, "title": match[1], "what": match[2] or ""})
    return found[:2]


def look_at(kit, folder):
    """Everything the homepage says about one toolkit."""
    counts, sizes = collections.Counter(), collections.Counter()
    for path in git(folder, "ls-files").splitlines():
        ending = os.path.splitext(path)[1]
        if path.startswith(NOT_OURS) or not os.path.isfile(os.path.join(folder, path)):
            continue
        if ending in LANGUAGES:
            sizes[LANGUAGES[ending]] += os.path.getsize(os.path.join(folder, path))
        if path.startswith("tests/") and ending in TESTS:
            counts["tests"] += len(re.findall(TESTS[ending], read(folder, path), re.MULTILINE))
        if ending == ".yar":
            counts["rules"] += len(re.findall(RULE, read(folder, path), re.MULTILINE))
        if ending == ".stix2" and "/optional/" not in path:
            counts["indicators"] += sum(part["type"] == "indicator" for part in json.loads(read(folder, path))["objects"])
    return {**kit, "version": version_of(kit, folder), "changed": git(folder, "log", "-1", "--format=%as").strip(),
            "news": news_of(folder), "counts": counts, "sizes": sizes}


# --------------------------------------------------------------------------------- writing the homepage

def plain(words):
    """Text from a commit, made safe: nothing in it can turn into a link, a picture or HTML."""
    words = " ".join(re.sub(r"[\x00-\x1f\x7f]", " ", words).split())
    words = words if len(words) <= 140 else words[:139].rstrip() + "…"
    words = re.sub(r"([\\`*_{}\[\]()#|~!])", r"\\\1", html.escape(words, quote=False))
    return words.replace("://", ":&#8203;//").replace("@", "&#64;").replace("www.", "www&#46;")


def link(kit, more=""):
    return f'https://github.com/{OWNER}/{kit["repo"]}{more}'


def picture(name, says, width, target):
    """No spaces in here: GitHub would underline them as part of the link."""
    return (f'<a href="{target}"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
            f'<img src="assets/{name}-light.svg" width="{width}" alt="{html.escape(says)}"></picture></a>')


def side_by_side(shown):
    return '<p align="center">' + "<!--\n-->".join(shown) + "</p>"


def cards(kits):
    return side_by_side(picture(f'card-{kit["repo"].lower()}', pictures.card_says(kit), pictures.WIDTH, link(kit)) for kit in kits)


def status(kits):
    # On a phone GitHub shrinks the pictures in a table to the width of the heading. The spaces keep it wide enough.
    lines = [f"| Toolkit | Tests{'&nbsp;' * 32} | Version | Last change |", "|:--|:--|:--|:--|"]
    for kit in kits:
        tests = link(kit, f'/actions/workflows/{kit["tests"]}')
        lines.append(f'| [{kit["name"]}]({link(kit)}) | [![Tests of {kit["name"]}]({tests}/badge.svg?branch=main)]({tests}) | '
                     f'{kit["version"]} | {kit["changed"]} |')
    return "\n".join(lines)


def news(kits):
    entries = sorted(((entry, kit) for kit in kits for entry in kit["news"]), key=lambda pair: -pair[0]["time"])
    lines = []
    for entry, kit in entries[:6]:
        what = f': {plain(entry["what"])}' if entry["what"] else ""
        lines.append(f'- {entry["day"]} **[{plain(entry["title"])}]({link(kit, "/commit/" + entry["commit"])})**{what}')
    return "\n".join(lines)


def totals(kits):
    counts, sizes = sum((kit["counts"] for kit in kits), collections.Counter()), sum((kit["sizes"] for kit in kits), collections.Counter())
    rows = [(counts["tests"], "automatic tests"), (counts["rules"], "YARA rules"), (counts["indicators"], "indicators of compromise")]
    whole = sum(sizes.values())
    return rows, [(name, size / whole) for name, size in sizes.most_common(4) if size / whole >= 0.005]


def numbers(kits):
    rows, shares = totals(kits)
    return side_by_side([
        picture("numbers", pictures.numbers_says(rows), pictures.WIDTH, f"https://github.com/{OWNER}/{OWNER}/blob/main/homepage/build.py"),
        picture("languages", pictures.languages_says(shares), pictures.WIDTH, f"https://github.com/{OWNER}?tab=repositories")])


def fill(readme, name, words):
    """Puts words between <!-- name --> and <!-- /name -->. If these lines were taken out, the part stays out."""
    start, end = f"<!-- {name} -->", f"<!-- /{name} -->"
    if readme.count(start) != 1 or readme.count(end) != 1 or readme.index(start) > readme.index(end):
        print(f"README.md has no place for: {name}")
        return readme
    return f"{readme[:readme.index(start)]}{start}\n\n{words}\n\n{readme[readme.index(end):]}"


def draw(kits):
    """File name and content of every picture."""
    rows, shares = totals(kits)
    drawn = {}
    for theme in pictures.THEMES:
        drawn[f"banner-{theme}.svg"] = pictures.banner(theme)
        drawn[f"numbers-{theme}.svg"] = pictures.numbers(rows, theme)
        drawn[f"languages-{theme}.svg"] = pictures.languages(shares, theme)
        for position, kit in enumerate(kits):
            drawn[f'card-{kit["repo"].lower()}-{theme}.svg'] = pictures.card(kit, theme, position)
    return drawn


def save(path, words):
    old = read(TOP, path) if os.path.exists(os.path.join(TOP, path)) else None
    if words != old:
        with open(os.path.join(TOP, path), "w", encoding="utf-8", newline="\n") as file:
            file.write(words)
        print(f"Changed: {path}")


def main():
    parser = argparse.ArgumentParser(description="Reads the toolkits and brings the homepage up to date.")
    parser.add_argument("--from", dest="folder", help="folder with copies of the toolkits, instead of getting them from GitHub")
    folder = parser.parse_args().folder
    with tempfile.TemporaryDirectory() as temporary:
        if not folder:
            folder = temporary
            fetch(folder)
        kits = [look_at(kit, os.path.join(folder, kit["repo"])) for kit in TOOLKITS]

    # Only now, when everything was read and drawn, is anything written.
    drawn, readme = draw(kits), read(TOP, "README.md")
    for name, part in (("cards", cards), ("status", status), ("numbers", numbers), ("news", news)):
        readme = fill(readme, name, part(kits))
    os.makedirs(os.path.join(TOP, "assets"), exist_ok=True)
    for name, content in drawn.items():
        save(f"assets/{name}", content)
    save("README.md", readme)


if __name__ == "__main__":
    main()
