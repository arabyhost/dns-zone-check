"""The command: its words, its exit codes and its SARIF report. Not inside Sublime Text, whose Python cannot be started."""
import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "dnszone", "__init__.py"), encoding="utf-8") as f:
    VERSION = re.search(r'__version__ = "(.+)"', f.read()).group(1)


@unittest.skipIf("sublime" in sys.modules, "runs outside the editor")
class Command(unittest.TestCase):
    bad = "$ORIGIN example.com.\n$TTL 3600\n@ IN SOA ns1 admin 1 7200 3600 1209600 3600\n@ IN NS ns1\n@ IN NS ns2\nns1 IN A 192.0.2.1\nns2 IN A 192.0.2.2\n"
    bad += 'www IN CNAME example.net\n@ IN TXT "v=spf1 mx +all"\n_dmarc IN TXT "v=DMARC1; p=block"\n"😀" IN A 300.1.1.1\n'

    def call(self, *words, text=""):
        done = subprocess.run([sys.executable, "-m", "dnszone", *words], input=text.encode("utf-8"), stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=ROOT,
                              env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        return done.returncode, done.stdout.decode("utf-8"), done.stderr.decode("utf-8")

    def test_sarif(self):
        code, out, _ = self.call("--format", "sarif", "-", text=self.bad)
        run = json.loads(out)["runs"][0]
        lines = self.call("-", text=self.bad)[1].splitlines()
        self.assertEqual(code, 1)
        self.assertEqual(len(lines), len(run["results"]))
        for line, result in zip(lines, run["results"]):
            region = result["locations"][0]["physicalLocation"]["region"]
            self.assertTrue(line.startswith("-:%d:" % region["startLine"]), (line, region))
            self.assertTrue(line.endswith("%s: %s" % (result["level"], result["message"]["text"])))
            self.assertIn(result["ruleId"], {r["id"] for r in run["tool"]["driver"]["rules"]})
        rules = {r["ruleId"] for r in run["results"]}
        self.assertTrue({"cname", "spf", "dmarc", "address"} <= rules, rules)

    def test_sarif_of_a_good_zone(self):
        code, out, _ = self.call("--format=sarif", os.path.join("tests", "good.zone"))
        self.assertEqual((code, json.loads(out)["runs"][0]["results"]), (0, []))

    def test_words(self):
        self.assertEqual(self.call("--version")[1].strip(), "dns-zone-check " + VERSION)
        self.assertIn("AXFR", self.call("--help")[1])
        self.assertEqual(self.call()[0], 1)
        for words in (["--format"], ["--format", "xml", "a"], ["--formats=text", "a"]):
            code, _, said = self.call(*words)
            self.assertEqual((code, "text, sarif" in said), (1, True), words)

    def test_one_version(self):
        for name, line in (("pyproject.toml", 'version = "%s"'), (os.path.join("snap", "snapcraft.yaml"), "version: '%s'")):
            with open(os.path.join(ROOT, name), encoding="utf-8") as f:
                self.assertIn(line % VERSION, f.read())


if __name__ == "__main__":
    unittest.main()
