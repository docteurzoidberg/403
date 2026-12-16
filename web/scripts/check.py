#!/usr/bin/env python3
"""Checks the Crazy 403 repository before it is published.

Standard library only: it runs anywhere Python 3.9+ runs, without the site's
venv (Lucien's publish-403, the pre-push hook, GitHub Actions).

Errors (exit code 1, the push is refused):
  - local only: nothing under plans/ or prompts/ may be versioned;
  - secrets: Discord ids, tokens, private keys, local IP addresses and home
    paths in any versioned text file (the repository and the site are public);
  - links: every link and image of the site's pages must lead to a file or a
    page that is published, and every #anchor to a heading of that page;
  - budget: amounts, statuses, phase subtotals and the global summary of
    budget.md must add up.
Warnings (reported, never blocking):
  - journals: dated entries (### YYYY-MM-DD — title), most recent first;
  - lists: items written as checkboxes;
  - menu: site pages neither in the nav of zensical.yml nor excluded.

Usage:
  python3 web/scripts/check.py              # files as they are on disk
  python3 web/scripts/check.py --rev HEAD   # files as committed in HEAD
  python3 web/scripts/check.py --external   # also try the links to other sites
"""

import argparse
import concurrent.futures
import fnmatch
import posixpath
import re
import subprocess
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

DOCS = "web/docs/"
CONFIG = "web/zensical.yml"
SELF = "web/scripts/check.py"
BINARY_EXT = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".mp4",
    ".mov", ".webm", ".woff", ".woff2", ".ttf", ".otf", ".3mf", ".stl", ".f3d",
    ".step", ".stp", ".blend", ".heic", ".xlsx", ".docx",
}

LIST_FILES = [
    "vehicule/02-preparation-export/pieces-a-acheter.md",
    "vehicule/02-preparation-export/taches.md",
    "vehicule/03-restauration-maroc/taches.md",
    "vehicule/04-preparation-raid/taches.md",
    "raid/01-inscription/taches.md",
    "raid/02-sponsoring/taches.md",
]
JOURNAL_FILES = [
    "vehicule/01-achat/suivi.md",
    "vehicule/02-preparation-export/suivi.md",
    "vehicule/03-restauration-maroc/suivi.md",
    "vehicule/04-preparation-raid/suivi.md",
    "raid/01-inscription/suivi.md",
]


# ---------------------------------------------------------------- report

class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def error(self, where, message):
        self.errors.append((where, message))

    def warn(self, where, message):
        self.warnings.append((where, message))

    def print(self, quiet=False):
        for title, items in (("ERROR", self.errors), ("warning", self.warnings)):
            if quiet and title == "warning":
                continue
            for where, message in items:
                print(f"{title}: {where}: {message}")
        print(f"check.py: {len(self.errors)} error(s), {len(self.warnings)} warning(s)")


# ---------------------------------------------------------------- files

class Files:
    """The repository's files, read from disk or from a commit."""

    def __init__(self, root, rev=None):
        self.root = root
        self.rev = rev
        self.modes = {}  # path -> git mode ("120000" = symlink)
        if rev:
            out = self._git("ls-tree", "-r", "-z", rev)
            for entry in out.split(b"\0"):
                if entry:
                    meta, path = entry.split(b"\t", 1)
                    self.modes[path.decode()] = meta.split()[0].decode()
        else:
            out = self._git("ls-files", "-s", "-z")
            for entry in out.split(b"\0"):
                if entry:
                    meta, path = entry.split(b"\t", 1)
                    path = path.decode()
                    if (root / path).exists() or (root / path).is_symlink():
                        self.modes[path] = meta.split()[0].decode()
            out = self._git("ls-files", "--others", "--exclude-standard", "-z")
            for path in out.decode().split("\0"):
                if path:
                    self.modes[path] = "120000" if (root / path).is_symlink() else "100644"
        self._cache = {}

    def _git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), *args],
                              check=True, capture_output=True).stdout

    def paths(self):
        return self.modes.keys()

    def is_symlink(self, path):
        return self.modes.get(path) == "120000"

    def read_bytes(self, path):
        if path not in self._cache:
            if self.rev:
                self._cache[path] = self._git("show", f"{self.rev}:{path}")
            elif self.is_symlink(path):
                self._cache[path] = str(Path(self.root / path).readlink()).encode()
            else:
                self._cache[path] = (self.root / path).read_bytes()
        return self._cache[path]

    def read_text(self, path):
        return self.read_bytes(path).decode("utf-8", errors="replace")


# ---------------------------------------------------------------- markdown helpers

FENCE = re.compile(r"^\s*(`{3,}|~{3,})")


def strip_code(text):
    """Blanks fenced blocks and inline code, keeping the line numbers."""
    lines, fence = [], None
    for line in text.split("\n"):
        match = FENCE.match(line)
        if fence:
            if match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence):
                fence = None
            lines.append("")
            continue
        if match:
            fence = match.group(1)
            lines.append("")
            continue
        lines.append(re.sub(r"(`+)(?:(?!\1).)+?\1", "", line))
    return lines


def slugify(value):
    """Python-Markdown's default toc slug, the one the site uses."""
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    value = re.sub(r"[^\w\s-]", "", value).strip().lower()
    return re.sub(r"[-\s]+", "-", value)


def heading_text(raw):
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", raw)           # images
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)       # links
    text = re.sub(r"<[^>]+>", "", text)                         # html tags
    text = re.sub(r"[*_~]{1,3}", "", text)                      # emphasis
    return text.replace("&amp;", "&").strip()


def anchors_of(text):
    ids, seen = set(), {}
    for line in strip_code(text):
        match = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if match:
            raw = match.group(2)
            custom = re.search(r"\{[^}]*#([\w-]+)[^}]*\}\s*$", raw)
            if custom:
                ids.add(custom.group(1))
                continue
            slug = slugify(heading_text(raw))
            if slug in seen:
                seen[slug] += 1
                ids.add(f"{slug}_{seen[slug]}")
            else:
                seen[slug] = 0
                ids.add(slug)
        for html_id in re.findall(r"""\b(?:id|name)\s*=\s*["']([^"']+)["']""", line):
            ids.add(html_id)
    return ids


LINK = re.compile(r"\]\(\s*(<[^>]*>|[^)\s]*)")
REF_DEF = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*(<[^>]*>|\S+)")
HTML_LINK = re.compile(r"""\b(?:src|href)\s*=\s*["']([^"']*)["']""")
SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:|^//")


def links_of(text):
    """(line number, target) of every link and image of a page."""
    found = []
    for number, line in enumerate(strip_code(text), 1):
        targets = [m.group(1) for m in LINK.finditer(line)]
        targets += [m.group(1) for m in HTML_LINK.finditer(line)]
        ref = REF_DEF.match(line)
        if ref:
            targets.append(ref.group(1))
        for target in targets:
            target = target.strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1]
            found.append((number, target))
    return found


# ---------------------------------------------------------------- site map

def read_config(files):
    # Commits from before the move to Zensical have web/mkdocs.yml instead
    config = next((c for c in (CONFIG, "web/mkdocs.yml") if c in files.modes), None)
    if config is None:
        return [], []
    text = files.read_text(config)
    excludes, nav, section = [], [], None
    for line in text.split("\n"):
        if re.match(r"^\S", line):
            section = line.split(":")[0].strip()
            continue
        if section == "exclude_docs" and line.strip() and not line.strip().startswith("#"):
            excludes.append(line.strip())
        elif section == "nav":
            nav += re.findall(r"([\w./'-]+\.md)\s*$", line)
    return excludes, nav


def excluded(site_path, patterns):
    if any(part.startswith(".") for part in site_path.split("/")):
        return True
    for pattern in patterns:
        pattern = pattern.lstrip("/")
        if pattern.endswith("/**"):
            if site_path.startswith(pattern[:-2]):
                return True
        elif fnmatch.fnmatchcase(site_path, pattern):
            return True
    return False


def site_map(files, excludes):
    """Site path (relative to web/docs) -> repository path, published files only."""
    mapping = {}
    for path in files.paths():
        if not path.startswith(DOCS):
            continue
        site = path[len(DOCS):]
        if files.is_symlink(path):
            target = posixpath.normpath(posixpath.join(posixpath.dirname(path),
                                                       files.read_text(path).strip()))
            for repo_path in files.paths():
                if repo_path == target:
                    mapping[site] = repo_path
                elif repo_path.startswith(target + "/") and not files.is_symlink(repo_path):
                    mapping[site + repo_path[len(target):]] = repo_path
        else:
            mapping[site] = path
    return {site: repo for site, repo in mapping.items() if not excluded(site, excludes)}


# ---------------------------------------------------------------- checks

def check_links(files, site, report, external_links):
    pages = {s: r for s, r in site.items() if s.endswith(".md")}
    anchors = {}
    folders = {posixpath.dirname(s) for s in site}
    folders |= {f.rsplit("/", i)[0] for f in folders for i in range(1, f.count("/") + 1)}

    def page_anchors(site_path):
        if site_path not in anchors:
            anchors[site_path] = anchors_of(files.read_text(pages[site_path]))
        return anchors[site_path]

    for site_path, repo_path in sorted(pages.items()):
        for number, target in links_of(files.read_text(repo_path)):
            where = f"{repo_path}:{number}"
            if not target or SCHEME.match(target):
                if target.startswith(("http://", "https://")):
                    external_links.append((where, target))
                continue
            path, _, anchor = target.partition("#")
            path = urllib.parse.unquote(path.split("?")[0])
            anchor = urllib.parse.unquote(anchor)
            if not path:
                if anchor and anchor not in page_anchors(site_path):
                    report.error(where, f"anchor #{anchor} does not exist in this page")
                continue
            if path.startswith("/"):
                report.error(where, f"absolute link {target}: use a relative path")
                continue
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(site_path), path))
            if resolved.startswith("../") or resolved == "..":
                report.error(where, f"{target} points outside the site")
                continue
            if resolved in site:
                if anchor and resolved in pages and anchor not in page_anchors(resolved):
                    report.error(where, f"anchor #{anchor} does not exist in {site[resolved]}")
                continue
            if resolved in folders or resolved == ".":
                index = [f"{resolved}/index.md", f"{resolved}/README.md"]
                if not any(i in pages for i in index):
                    report.error(where, f"{target} is a folder: the site has no page there")
                continue
            in_repo = any(repo == resolved or repo.endswith("/" + resolved)
                          for repo in files.paths())
            kind = "image" if re.search(r"\.(png|jpe?g|gif|webp|svg)$", path, re.I) else "file"
            if in_repo:
                report.error(where, f"{kind} {target} exists but is not published (excluded)")
            else:
                report.error(where, f"{kind} {target} not found")


def check_external(external_links, report):
    unique = {}
    for where, url in external_links:
        unique.setdefault(url.split("#")[0], where)

    def probe(url):
        headers = {"User-Agent": "Mozilla/5.0 (compatible; link-check)"}
        for method in ("HEAD", "GET"):
            try:
                request = urllib.request.Request(url, method=method, headers=headers)
                with urllib.request.urlopen(request, timeout=15) as response:
                    return response.status
            except urllib.error.HTTPError as error:
                if method == "HEAD" and error.code in (403, 405, 501):
                    continue
                return error.code
            except Exception as error:  # DNS, timeout, TLS
                return f"{type(error).__name__}"
        return None

    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        results = dict(zip(unique, pool.map(probe, unique)))
    for url, status in sorted(results.items()):
        if isinstance(status, int) and status < 400:
            continue
        if status in (401, 403, 429, 999):
            report.warn(unique[url], f"{url}: the site refuses robots ({status}), check by hand")
        else:
            report.warn(unique[url], f"{url}: {status}")
    print(f"check.py: {len(results)} external link(s) tried")


SECRETS = [
    (r"(?<![\w.])\d{17,20}(?!\w|\.\d)", "a Discord id (17-20 digits)"),
    (r"[MN][A-Za-z\d_-]{23,25}\.[\w-]{6}\.[\w-]{27,}", "a Discord bot token"),
    (r"discord(?:app)?\.com/api/webhooks/", "a Discord webhook"),
    (r"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}", "a GitHub token"),
    (r"sk-ant-[\w-]{20,}|sk-[A-Za-z0-9]{40,}", "an API key"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "a private key"),
    (r"(?<![\d.])(?:192\.168|10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}(?![\d.])",
     "a local IP address"),
    (r"/home/[a-z_][\w-]*/|/Users/[A-Za-z][\w.-]*/|[A-Za-z]:\\\\?Users\\\\?|/mnt/[a-z]/Users/",
     "a local home path"),
]


LOCAL_ONLY = ("plans/", "prompts/")


def check_local_only(files, report):
    """Briefs, studies and plans stay on the PC: never versioned."""
    for path in sorted(files.paths()):
        if path.startswith(LOCAL_ONLY):
            report.error(path, "plans/ and prompts/ stay local: git rm --cached it")


def check_secrets(files, report):
    patterns = [(re.compile(p), label) for p, label in SECRETS]
    for path in sorted(files.paths()):
        if path == SELF or files.is_symlink(path) or Path(path).suffix.lower() in BINARY_EXT:
            continue
        data = files.read_bytes(path)
        if b"\0" in data[:4096]:
            continue
        for number, line in enumerate(data.decode("utf-8", errors="replace").split("\n"), 1):
            for pattern, label in patterns:
                if pattern.search(line):
                    report.error(f"{path}:{number}", f"looks like {label}")


AMOUNT = re.compile(r"^\d{1,3}(?: \d{3})*(?:\.\d{1,2})?$")
STATUS = re.compile(r"^(?:✅ (?:Payé|Reçu(?: \d{4}-\d{2}-\d{2})?|Offert)|💭 (?:À acheter|À renseigner))$")
NUMBER = re.compile(r"\d{1,3}(?:[  ]\d{3})*(?:\.\d{1,2})?")


def to_float(text):
    return float(re.sub(r"[  ]", "", text))


def euros(value):
    return f"{value:,.2f}".replace(",", " ")


def first_number(text):
    match = NUMBER.search(text)
    return to_float(match.group(0)) if match else None


def check_budget(files, report):
    path = "budget.md"
    if path not in files.modes:
        return
    lines = files.read_text(path).split("\n")
    phases, current, summary = {}, None, False
    for number, line in enumerate(lines, 1):
        where = f"{path}:{number}"
        heading = re.match(r"^## Phase (\d+)", line)
        if heading:
            current = phases.setdefault(int(heading.group(1)), {
                "real": 0.0, "planned": 0.0, "real_rows": 0, "subtotal": None,
                "planned_line": None, "line": number})
            continue
        if line.startswith("## "):
            current = None
            summary = "capitulatif" in line
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.startswith("|") else None
        separator = cells is not None and all(c and set(c) <= set("-: ") for c in cells)
        if current is not None and cells and len(cells) == 5 and cells[0] != "Date" \
                and not separator:
            amount, kind, status = cells[2], cells[3], cells[4]
            if amount != "-" and not AMOUNT.match(amount):
                report.error(where, f"amount '{amount}': write it like 1 750 or 230.80, or -")
                continue
            if kind not in ("Réel", "Prévisionnel"):
                report.error(where, f"type '{kind}': Réel or Prévisionnel")
            if not STATUS.match(status):
                report.error(where, f"status '{status}' is not one of ✅ Payé, ✅ Reçu [date], "
                                    "✅ Offert, 💭 À acheter, 💭 À renseigner")
            elif kind == "Réel" and status.startswith("💭"):
                report.warn(where, f"Réel with status {status}")
            elif kind == "Prévisionnel" and status.startswith("✅"):
                report.warn(where, f"Prévisionnel with status {status}")
            value = 0.0 if amount == "-" else to_float(amount)
            if kind == "Réel":
                current["real"] += value
                current["real_rows"] += 1
            elif kind == "Prévisionnel":
                current["planned"] += value
            continue
        if current is not None and line.startswith("**Sous-total"):
            current["subtotal"] = (number, first_number(line.split(":", 1)[-1]))
        elif current is not None and line.startswith("**Prévisionnel"):
            current["planned_line"] = (number, first_number(line.split(":", 1)[-1]))
        elif summary and cells and len(cells) == 3:
            row = re.match(r"^(\d+)\s*-", cells[0])
            total = "TOTAL" in cells[0]
            if not (row or total):
                continue
            real, planned = first_number(cells[1]), first_number(cells[2])
            if total:
                want_real = sum(p["real"] for p in phases.values())
                want_planned = sum(p["planned"] for p in phases.values())
                label = "TOTAL"
            else:
                phase = phases.get(int(row.group(1)))
                if phase is None:
                    report.error(where, f"summary row for a phase {row.group(1)} that does not exist")
                    continue
                want_real, want_planned = phase["real"], phase["planned"]
                label = f"phase {row.group(1)}"
            if abs((real or 0.0) - want_real) > 0.005:
                report.error(where, f"summary, {label}: réel payé {cells[1]}, the rows add up to "
                                    f"{euros(want_real)}")
            if abs((planned or 0.0) - want_planned) > 0.005:
                report.error(where, f"summary, {label}: prévisionnel {cells[2]}, the rows add up to "
                                    f"{euros(want_planned)}")
    for number_, phase in sorted(phases.items()):
        where = f"{path}:{phase['line']}"
        if phase["subtotal"] is None:
            report.error(where, f"phase {number_}: no **Sous-total réel payé** line")
        else:
            line, value = phase["subtotal"]
            if abs((value or 0.0) - phase["real"]) > 0.005:
                report.error(f"{path}:{line}", f"phase {number_}: subtotal {value}, the Réel rows "
                                               f"add up to {phase['real']:.2f}")
        if phase["planned_line"] is not None:
            line, value = phase["planned_line"]
            if value is None and phase["planned"] > 0:
                report.error(f"{path}:{line}", f"phase {number_}: no planned amount, the "
                                               f"Prévisionnel rows add up to {phase['planned']:.2f}")
            elif value is not None and abs(value - phase["planned"]) > 0.005:
                report.error(f"{path}:{line}", f"phase {number_}: planned {value}, the "
                                               f"Prévisionnel rows add up to {phase['planned']:.2f}")


DATED = re.compile(r"^(\d{4})-(\d{2}|\?\?)(?:-(\d{2}|\?\?))?\s*(?:—|–|-)\s*\S")


def check_journals(files, report):
    for path in JOURNAL_FILES:
        if path not in files.modes:
            continue
        in_journal, previous = False, None
        for number, line in enumerate(strip_code(files.read_text(path)), 1):
            if line.startswith("## "):
                in_journal = line.strip() == "## Journal"
                continue
            if not in_journal or not line.startswith("### "):
                continue
            match = DATED.match(line[4:].strip())
            if not match:
                report.warn(f"{path}:{number}", "journal entry without a date: "
                                                "### YYYY-MM-DD — title")
                continue
            year, month, day = match.group(1), match.group(2), match.group(3)
            if "??" in (month, day or ""):
                continue
            key = (year, month, day or "00")
            if previous and key > previous:
                report.warn(f"{path}:{number}", "entry more recent than the one above it: "
                                                "the most recent entry goes first")
            previous = key


def check_lists(files, report):
    good = re.compile(r"^- (?:~~)?\[[ xX]\] \S")
    for path in LIST_FILES:
        if path not in files.modes:
            continue
        started = False
        for number, line in enumerate(strip_code(files.read_text(path)), 1):
            if line.startswith("## "):
                started = True
                continue
            if not started or not line.strip() or line[0].isspace() or line.startswith("#"):
                continue
            if re.match(r"^[-*+]\s", line) or re.match(r"^-\[", line):
                if not good.match(line):
                    report.warn(f"{path}:{number}", "list item without a checkbox: "
                                                    "- [ ] item or - [x] item")


def check_nav(site, nav, report):
    pages = {s for s in site if s.endswith(".md")}
    for entry in nav:
        if entry not in pages:
            report.error(CONFIG, f"the menu lists {entry}, which is not a published page")
    for page in sorted(pages - set(nav)):
        report.warn(site[page], "page published but not in the menu of zensical.yml "
                                "(add it to nav, or to exclude_docs)")


# ---------------------------------------------------------------- main

def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--rev", help="check the files of this commit instead of the disk")
    parser.add_argument("--external", action="store_true",
                        help="also try the links to other sites (warnings only)")
    parser.add_argument("--quiet", action="store_true", help="print errors only")
    args = parser.parse_args()

    root = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], check=True,
                               capture_output=True, text=True,
                               cwd=Path(__file__).resolve().parent).stdout.strip())
    files = Files(root, args.rev)
    report = Report()
    excludes, nav = read_config(files)
    site = site_map(files, excludes)
    external_links = []

    check_local_only(files, report)
    check_secrets(files, report)
    check_links(files, site, report, external_links)
    check_budget(files, report)
    check_journals(files, report)
    check_lists(files, report)
    check_nav(site, nav, report)
    if args.external:
        check_external(external_links, report)

    report.print(args.quiet)
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
