"""The findings as SARIF 2.1.0, the form that GitHub code scanning and many other programs read."""
import os

from . import __version__
from .mail import is_dmarc, is_spf
from .parser import parse

DOCS = "https://arabyhost.com/docs/dns-zone-check/reference/"
RULES = {
    "names": "Names and the form of the file",
    "cname": "CNAME records",
    "address": "A and AAAA records",
    "servers": "MX, NS and SRV records",
    "soa": "The SOA record",
    "caa": "CAA records",
    "txt": "TXT records",
    "spf": "SPF records",
    "dkim": "DKIM records",
    "dmarc": "DMARC records",
}
KINDS = {"CNAME": "cname", "A": "address", "AAAA": "address", "MX": "servers", "NS": "servers", "SRV": "servers", "SOA": "soa", "CAA": "caa", "SPF": "spf"}


def rule(problem, records):
    """What the finding is about: the kind of the record where it stands."""
    for r in records:
        if r.start <= problem.start <= r.end:
            if r.owner and r.owner.start <= problem.start < r.owner.end:
                break
            if r.type != "TXT":
                return KINDS.get(r.type, "names")
            text = "".join(t.text for t in r.data)
            if is_spf(text):
                return "spf"
            if is_dmarc(text) or r.name.startswith("_dmarc."):
                return "dmarc"
            return "dkim" if "._domainkey." in r.name + "." else "txt"
    return "names"


def place(text, at):
    before = text.rfind("\n", 0, at) + 1
    return text.count("\n", 0, at) + 1, len(text[before:at].encode("utf-16-le")) // 2 + 1


def report(found):
    """`found` has a path, a text and the list of its problems for each file."""
    results, used = [], set()
    for path, text, problems in found:
        records = parse(text).records if problems else []
        for p in problems:
            name = rule(p, records)
            used.add(name)
            line, column = place(text, p.start)
            last, end = place(text, max(p.end, p.start))
            region = {"startLine": line, "startColumn": column}
            if (last, end) > (line, column):
                region.update(endLine=last, endColumn=end)
            results.append({
                "ruleId": name,
                "level": p.level,
                "message": {"text": p.message},
                "locations": [{"physicalLocation": {"artifactLocation": {"uri": path.replace(os.sep, "/")}, "region": region}}],
            })
    rules = [{
        "id": name,
        "shortDescription": {"text": text},
        "helpUri": DOCS + ("mail/" if name in ("txt", "spf", "dkim", "dmarc") else "records/"),
    } for name, text in RULES.items() if name in used]
    driver = {"name": "dns-zone-check", "version": __version__, "informationUri": "https://github.com/arabyhost/dns-zone-check", "rules": rules}
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [{"tool": {"driver": driver}, "columnKind": "utf16CodeUnits", "results": results}],
    }
