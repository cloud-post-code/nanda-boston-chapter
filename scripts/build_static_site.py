"""Build the static-only site: the landing page from `site/` plus a join form.

    python scripts/build_static_site.py --api-url https://app.example.org --out static-site

The output is plain files for any static host (GitHub Pages). The join form posts name and
email to `<api-url>/api/join`; that app must list the static site's address in JOIN_ORIGINS.
"""

import argparse
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
EXTRAS = Path(__file__).resolve().parent / "static_site"

# The full site has accounts and sign-in; the static one has only the join form.
REWRITES = [
    ('          <a class="nav-signin" href="/sign-in">Member sign in</a>\n', ""),
    ('href="/sign-up"', 'href="join.html"'),
    (
        "There is no long form to fill in. You join the Boston chapter through the AI agent "
        "you already use, and it stays your way in to everything the chapter does.",
        "Join now with your name and email. Then connect the AI agent you already use, and it "
        "becomes your way in to everything the chapter does.",
    ),
    ("<h3>Create your account</h3>", "<h3>Join the chapter</h3>"),
    (
        "Sign up for a chapter account. It gives your agent a member identity to connect to.",
        "Leave your name and email. No account, no password.",
    ),
    (
        "Create an account, connect your agent, and confirm your membership.",
        "Join the chapter with your name and email.",
    ),
]


def rewrite(html: str) -> str:
    for old, new in REWRITES:
        if old not in html:
            raise SystemExit(f"site/index.html no longer contains: {old!r}")
        html = html.replace(old, new)
    for leftover in ("/sign-in", "/sign-up"):
        if leftover in html:
            raise SystemExit(f"static site would still link to {leftover}")
    return html


def join_page(index: str) -> str:
    """The landing page's own head, header and footer around the join form."""
    head, rest = index.split('  <main id="main">', 1)
    footer = rest.split("  </main>\n", 1)[1]
    head = head.replace('href="#', 'href="index.html#')
    head = head.replace("<title>", "<title>Join the chapter - ", 1)
    head = head.replace("</head>", '  <link rel="stylesheet" href="join.css">\n</head>', 1)
    footer = footer.replace('href="#', 'href="index.html#')
    scripts = '  <script src="config.js"></script>\n  <script src="join.js"></script>\n'
    footer = footer.replace("</body>", scripts + "</body>", 1)
    return head + (EXTRAS / "join_main.html").read_text() + footer


def build(api_url: str, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SITE, out, dirs_exist_ok=True)
    index = rewrite((SITE / "index.html").read_text())
    (out / "index.html").write_text(index)
    (out / "join.html").write_text(join_page(index))
    for name in ("join.css", "join.js"):
        shutil.copyfile(EXTRAS / name, out / name)
    config = {"apiUrl": api_url.rstrip("/")}
    (out / "config.js").write_text(f"window.NANDA_JOIN = {json.dumps(config)};\n")
    (out / ".nojekyll").write_text("")  # GitHub Pages: serve the files as they are


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--api-url", required=True, help="address of the app that records joins")
    parser.add_argument("--out", required=True, type=Path, help="folder to write the site into")
    args = parser.parse_args()
    build(args.api_url, args.out)
    print(f"Static site written to {args.out}")


if __name__ == "__main__":
    main()
