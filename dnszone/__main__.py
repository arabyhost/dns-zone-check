"""Checks DNS zone files.

  dns-zone-check example.com.zone          name one file or several
  dig @ns1.example.com example.com AXFR | dns-zone-check -
  dns-zone-check --format sarif *.zone     a report for GitHub code scanning and other programs

Each line of the answer is file:line:column: level: what is wrong. It leaves with 1 when there is an error."""
import json
import sys

from . import __version__
from .checks import check
from .parser import ERROR
from .sarif import report

FORMATS = ("text", "sarif")


def main(paths, form="text"):
    failed, found = False, []
    for path in paths:
        if path == "-":
            text = sys.stdin.read()
        else:
            try:
                with open(path, encoding="utf-8") as f:
                    text = f.read()
            except (OSError, UnicodeDecodeError) as e:
                print("%s: %s" % (path, e), file=sys.stderr)
                return 2
        problems = check(text)
        found.append((path, text, problems))
        for p in problems:
            if form == "text":
                line = text.count("\n", 0, p.start)
                column = p.start - (text.rfind("\n", 0, p.start) + 1)
                print("%s:%d:%d: %s: %s" % (path, line + 1, column + 1, p.level, p.message))
            failed = failed or p.level == ERROR
    if form == "sarif":
        print(json.dumps(report(found), indent=2))
    return 1 if failed else 0


def run():
    words = sys.argv[1:]
    if {"-h", "--help"} & set(words):
        print(__doc__)
        sys.exit(0)
    if "--version" in words:
        print("dns-zone-check " + __version__)
        sys.exit(0)
    form = "text"
    if words and words[0].startswith("--format"):
        name, equals, form = words.pop(0).partition("=")
        if not equals:
            form = words.pop(0) if words else ""
        if name != "--format" or form not in FORMATS:
            sys.exit("--format is one of: " + ", ".join(FORMATS))
    if not words:
        sys.exit(__doc__)
    sys.exit(main(words, form))


if __name__ == "__main__":
    run()
