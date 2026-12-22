from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path.cwd()
MISSING = []


class LocalAssetChecker(HTMLParser):
    def handle_starttag(self, tag, attrs):
        self._check_assets(attrs)

    def handle_startendtag(self, tag, attrs):
        self._check_assets(attrs)

    def _check_assets(self, attrs):
        for name, value in attrs:
            if name not in ("href", "src") or not value:
                continue

            parsed = urlsplit(value)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue

            path = unquote(parsed.path).lstrip("/")
            if not (ROOT / path).is_file():
                MISSING.append(value)


index = ROOT / "index.html"
if not index.is_file():
    raise SystemExit("index.html is missing")

parser = LocalAssetChecker()
parser.feed(index.read_text(encoding="utf-8"))

if MISSING:
    for asset in MISSING:
        print("Missing local asset: {}".format(asset))
    raise SystemExit(1)

print("All local assets referenced by index.html exist.")
