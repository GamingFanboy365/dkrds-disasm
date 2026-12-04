#!/usr/bin/env python3
"""Convert the Markdown wiki (wiki/*.md) to MediaWiki articles.

usage: tools/wiki2mediawiki.py [out_dir]      (default build/wiki_mediawiki)

Needs pandoc. One <Page_Name>.wiki per page, ready to paste into a MediaWiki
site whose page titles are the file names with spaces ("Walrus Cove"):
  - the page's own "# Title" heading is dropped (MediaWiki shows the title);
  - links to other wiki pages become [[Page Name|text]] ([[Page Name]] when the
    text is the title); links into the repo (../docs/...) become links to GitHub;
  - the two-column summary table at the top becomes a floating infobox;
  - each page gets [[Category:Diddy Kong Racing DS]] plus one of a fixed set of
    categories (Characters, Tracks, ...) chosen from its "Type" row.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIKI = os.path.join(ROOT, "wiki")
REPO_URL = "https://github.com/GamingFanboy365/dkrds-disasm/blob/main/"


# first matching keyword of the "Type" row -> category
CATEGORIES = [(("soundtrack", "music"), "Overview"), (("character",), "Characters"), (("arena",), "Battle arenas"),
              (("item", "collectible", "reward", "boost pad"), "Items"),
              (("mode", "race type", "menu", "feature", "challenge", "mini-game", "designer"), "Game modes"),
              (("world", "hub", "track group"), "Worlds"), (("track",), "Tracks"), (("vehicle",), "Vehicles")]


def title_of(name):
    return name.replace("_", " ")


def convert(md_path):
    md = open(md_path, encoding="utf-8").read()
    title = os.path.splitext(os.path.basename(md_path))[0]
    md = re.sub(r"\A# [^\n]*\n", "", md, count=1)
    out = subprocess.run(["pandoc", "-f", "gfm", "-t", "mediawiki", "--wrap=none"], input=md,
                         capture_output=True, text=True, check=True).stdout
    out = re.sub(r'^<span id="[^"]*"></span>\n', "", out, flags=re.M)

    def link(m):
        target, text = m.group(1), m.group(2)
        anchor = ""
        if "#" in target:
            target, anchor = target.split("#", 1)
            anchor = "#" + anchor
        if target.startswith("../"):
            return f"[{REPO_URL}{target[3:]}{anchor} {text}]"
        if target.endswith(".md"):
            page = title_of(target[:-3])
            if not anchor and text == page:
                return f"[[{page}]]"
            return f"[[{page}{anchor}|{text}]]"
        return m.group(0)
    out = re.sub(r"\[\[([^|\]]+)\|([^\]]+)\]\]", link, out)

    # first table: two columns with an empty header row -> infobox
    typ = None
    m = re.search(r'\{\| class="wikitable"\n\|-\n!\s*\n!\s*\n(.*?)\n\|\}', out, re.S)
    if m and out.index(m.group(0)) < 2000:
        body = m.group(1)
        t = re.search(r"\|\s*Type\s*\n\|\s*([^\n]+)", body)
        if t:
            typ = re.sub(r"<[^>]+>|\[\[[^|\]]*\|?|\]\]", "", t.group(1)).split("/")[0].strip()
        box = ('{| class="wikitable infobox" style="float:right; clear:right; margin:0 0 1em 1em; width:22em"\n'
               f'|+ {title_of(title)}\n{body}\n|}}')
        out = box + "\n" + out.replace(m.group(0), "", 1).lstrip("\n")   # infobox first, so it floats beside the intro
    cats = ["Diddy Kong Racing DS"]
    if typ:
        t = typ.lower()
        cat = next((c for keys, c in CATEGORIES if any(k in t for k in keys)), "Overview")
        cats.append(f"Diddy Kong Racing DS {cat.lower()}")
    out = re.sub(r"\n{3,}", "\n\n", out)
    out = out.rstrip() + "\n\n" + "\n".join(f"[[Category:{c}]]" for c in cats) + "\n"
    return title, out


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build", "wiki_mediawiki")
    os.makedirs(out_dir, exist_ok=True)
    n = 0
    for f in sorted(os.listdir(WIKI)):
        if f.endswith(".md"):
            title, text = convert(os.path.join(WIKI, f))
            open(os.path.join(out_dir, title + ".wiki"), "w", encoding="utf-8").write(text)
            n += 1
    print(f"{n} pages -> {out_dir}")


if __name__ == "__main__":
    main()
