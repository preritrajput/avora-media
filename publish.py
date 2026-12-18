"""Put Avora post/reel files online so the n8n Instagram workflow can use them.

Usage:
  python publish.py <name> <media file> [cover jpg]

Copies the files into media/<name>/, pushes them to GitHub (GitHub Pages serves them),
waits until the links work, and prints the public links as JSON.
"""
import json, pathlib, shutil, subprocess, sys, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
BASE = "https://preritrajput.github.io/avora-media"


def live(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=20) as r:
            return r.status == 200
    except Exception:
        return False


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    name, files = sys.argv[1], [pathlib.Path(p) for p in sys.argv[2:4]]
    folder = ROOT / "media" / name
    folder.mkdir(parents=True, exist_ok=True)
    urls = []
    for f in files:
        if f.stat().st_size > 95 * 1024 * 1024:
            sys.exit(f"{f.name} is over 95 MB, too big for GitHub")
        shutil.copy2(f, folder / f.name)
        urls.append(f"{BASE}/media/{name}/{f.name}")
    git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], check=True, capture_output=True, text=True)
    git("add", "-A")
    if subprocess.run(["git", "-C", str(ROOT), "diff", "--cached", "--quiet"]).returncode:
        git("commit", "-m", f"Add {name}\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>")
        git("push", "-q", "origin", "main")
    for _ in range(40):
        if all(live(u) for u in urls):
            break
        time.sleep(15)
    else:
        sys.exit("Files pushed, but the links are not live after 10 minutes: " + " ".join(urls))
    print(json.dumps({"media_url": urls[0], "cover_url": urls[1] if len(urls) > 1 else None}))


if __name__ == "__main__":
    main()
