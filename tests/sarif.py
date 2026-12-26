"""The mistakes of the bad zone stand in MegaLinter's SARIF report, at their lines. Called by megalinter.sh."""
import json
import sys

with open(sys.argv[1], encoding="utf-8") as f:
    found = [result for run in json.load(f)["runs"] for result in run["results"]]
lines = []
for result in found:
    place = result["locations"][0]["physicalLocation"]
    print(result["level"], place["artifactLocation"]["uri"], place["region"], result["message"]["text"])
    if "CNAME" in result["message"]["text"]:
        lines.append(place["region"]["startLine"])
assert 5 in lines or 6 in lines, lines
