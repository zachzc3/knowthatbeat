"""Build this site from the songdeck repo, where the game is edited.

    python build/sync.py ../songdeck

Copies the public game and changes only what depends on the address. If songdeck
changes in a way this script doesn't expect, it stops before touching a file.
Don't edit the copied files here: the next sync would undo it.
"""
import os
import re
import shutil
import sys

NEW = "https://knowthatbeat.com/"
OLD = "https://zachzc3.github.io/songdeck/"   # the printed QR codes open this address for good
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

COPY = ["guide.html", "news.html", "launch.css", "manifest.webmanifest", "og.jpg",
        "songs.json", "extras.json", "dates.json", "charts.json", "tags.json",
        "js/store.js", "js/local-save.js", "js/backup.js", "js/djz.js", "js/band.js", "vendor/fonts", "icons"]


def main(src):
    # after the move, songdeck's game lives in game.html and its index.html only sorts visitors
    game = "game.html" if os.path.exists(os.path.join(src, "game.html")) else "index.html"

    def edit(name, *changes):
        with open(os.path.join(src, name), encoding="utf-8") as f:
            text = f.read()
        for old, new in changes:
            if old not in text:
                sys.exit(f"sync stopped: {name} no longer contains {old!r}")
            text = text.replace(old, new)
        return text

    out = {
        "index.html": edit(
            game,
            ('<meta name="build" content="songdeck-', '<meta name="build" content="knowthatbeat-'),
            ("v.replace(/^songdeck-/", "v.replace(/^knowthatbeat-/"),
            # a card link opened here goes to the cards site
            ('location.replace("./cards.html" +', f'location.replace("{OLD}cards.html" +'),
            (f'content="{OLD}"', f'content="{NEW}"'),
            (f'content="{OLD}og.jpg', f'content="{NEW}og.jpg'),
        ),
        "sw.js": edit(
            "sw.js",
            # its own prefix, so the two sites never clear each other's offline copies
            ('const CACHE = "songdeck-', 'const CACHE = "knowthatbeat-'),
            ('k.startsWith("songdeck-")', 'k.startsWith("knowthatbeat-")'),
            ('  "./cards.html", "./manifest-cards.webmanifest",\n', ""),
            (' "./js/scanner.js",', ""),
            (', "./vendor/jsQR.js"', ""),
        ).replace(' "./game.html",', ""),
        "404.html": edit("404.html", (OLD, NEW)),
        "transfer.html": edit("transfer.html"),
        "js/transfer.js": re.sub(r'const newSite = "[^"]*"', f'const newSite = "{NEW}"', edit("js/transfer.js", ("const newSite = ", "const newSite = "))),
    }
    missing = [n for n in COPY if not os.path.exists(os.path.join(src, n))]
    if missing:
        sys.exit(f"sync stopped: songdeck is missing {missing}")
    page = re.search(r'name="build" content="([^"]+)"', out["index.html"]).group(1)
    if f'const CACHE = "{page}"' not in out["sw.js"]:
        sys.exit("sync stopped: the build in the page and CACHE in sw.js differ")

    for name in COPY:
        a, b = os.path.join(src, name), os.path.join(HERE, name)
        os.makedirs(os.path.dirname(b), exist_ok=True)
        if os.path.isdir(a):
            shutil.rmtree(b, ignore_errors=True)
            shutil.copytree(a, b)
        else:
            shutil.copyfile(a, b)
    for name, text in out.items():
        with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
            f.write(text)
    # every file the offline copy lists has to exist
    shell = re.findall(r'"\./([^"]+)"', re.search(r"const SHELL = \[(.*?)\];", out["sw.js"], re.S).group(1))
    lost = [n for n in shell if not os.path.exists(os.path.join(HERE, n))]
    if lost:
        sys.exit(f"sync stopped: sw.js lists files that aren't here: {lost}")
    print("synced", page)


if __name__ == "__main__":
    main(sys.argv[1])
