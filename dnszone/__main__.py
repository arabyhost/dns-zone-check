"""python3 -m dnszone example.com.zone"""
import sys

from .checks import check
from .parser import ERROR


def main(paths):
    failed = False
    for path in paths:
        with open(path, encoding="utf-8") as f:
            text = f.read()
        for p in check(text):
            line = text.count("\n", 0, p.start)
            column = p.start - (text.rfind("\n", 0, p.start) + 1)
            print("%s:%d:%d: %s: %s" % (path, line + 1, column + 1, p.level, p.message))
            failed = failed or p.level == ERROR
    return 1 if failed else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
