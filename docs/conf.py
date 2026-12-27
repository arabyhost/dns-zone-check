"""Builds the documentation: sphinx-build -W --keep-going docs docs/_build

What the pages say about a mistake is what the checker answers during the build. It stops when a sentence of the checker is
shown nowhere."""

import ast
import os
import re
import sys
import tomllib
from pathlib import Path

from docutils import nodes
from sphinx.util import logging
from sphinx.util.docutils import SphinxDirective

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import dnszone  # noqa: E402

project = "dns-zone-check"
author = "ArabyHost"
copyright = "ArabyHost, MIT licence"
release = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]

extensions = ["myst_parser"]
myst_heading_anchors = 3
# xn-- would become a dash
smartquotes = False
myst_enable_extensions = ["colon_fence", "deflist"]
exclude_patterns = ["_build"]
highlight_language = "none"

html_theme = "furo"
html_title = "dns-zone-check documentation"

html_baseurl = os.environ.get("READTHEDOCS_CANONICAL_URL", "https://arabyhost.com/docs/dns-zone-check/")
html_show_sourcelink = False
html_copy_source = False
html_theme_options = {
    "source_repository": "https://github.com/arabyhost/dns-zone-check/",
    "source_branch": "main",
    "source_directory": "docs/",
    "light_css_variables": {"color-brand-primary": "#0e4a50", "color-brand-content": "#115d59", "color-brand-visited": "#446369"},
    "dark_css_variables": {"color-brand-primary": "#7ae7cf", "color-brand-content": "#7ae7cf", "color-brand-visited": "#b3cdca"},
    "footer_icons": [{"name": "ArabyHost", "url": "https://arabyhost.com/en/", "html": "arabyhost.com", "class": ""}],
}

HEAD = """$ORIGIN example.com.
$TTL 3600
@ IN SOA ns1.example.net. admin.example.com. 1 7200 3600 1209600 3600
@ IN NS ns1.example.net.
@ IN NS ns2.example.net.
"""


def said(env):
    """What the checker said on the pages read so far. Kept on the environment, because Sphinx may read pages in several processes."""
    if not hasattr(env, "zone_said"):
        env.zone_said = set()
    return env.zone_said


class Finds(SphinxDirective):
    """Lines of a zone, and what the checker says about them. With "whole" they are the whole file."""

    has_content = True
    optional_arguments = 1

    def run(self):
        lines = "\n".join(self.content)
        problems = dnszone.check(("" if self.arguments else HEAD) + lines + "\n")
        if not problems:
            raise self.error("the checker finds nothing in: " + lines)
        said(self.env).update(p.message for p in problems)
        block = nodes.literal_block(lines, lines, language="none")
        block["classes"].append("zone")
        return [block, *self.parse_text_to_nodes("\n".join(f"- *{p.level}*: {code(p.message)}" for p in problems))]


class Fields(SphinxDirective):
    """The named tuples of the module, a line each: "Name: text". Their fields are read from the code."""

    has_content = True

    def run(self):
        text = dict(line.split(": ", 1) for line in self.content if line.strip())
        code = {name: thing for name, thing in vars(dnszone.parser).items() if hasattr(thing, "_fields")}
        if set(text) != set(code):
            raise self.error(f"the page and the code differ in {sorted(set(text) ^ set(code))}")
        rows = [f"| `{name}` | {', '.join(f'`{field}`' for field in code[name]._fields)} | {text[name]} |" for name in text]
        return self.parse_text_to_nodes("\n".join(["| Name | Fields | |", "| --- | --- | --- |", *rows]))


def code(sentence):
    """The parts between typographic quotes are values, so show them as code."""
    sentence = re.sub(r"([*_<\\])", r"\\\1", sentence)
    return re.sub("“([^”]*)”", lambda m: "`" + m[1].replace("\\", "") + "`", sentence)


def sentences():
    """Every sentence the checker can say, as patterns, read from its source."""
    for file in Path(dnszone.__file__).parent.glob("*.py"):
        if file.name == "__main__.py":
            continue
        tree = ast.parse(file.read_text(encoding="utf-8"))
        docs = {id(n.body[0].value) for n in ast.walk(tree) if hasattr(n, "body") and isinstance(n.body, list) and n.body and isinstance(n.body[0], ast.Expr)}
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs and re.match(r"[A-Z“% ][^ ]* .*(\.|\.”)$|“%s” is an IPv", node.value):
                yield node.value, ".*".join(re.escape(part) for part in re.split(r"%[sd]", node.value))


def nothing_missing(app, env):
    for text, pattern in sentences():
        if not any(re.search(pattern, sentence) for sentence in said(env)):
            logging.getLogger(__name__).warning("no page shows this sentence of the checker: %s", text)


def setup(app):
    app.add_directive("finds", Finds)
    app.add_directive("fields", Fields)
    app.connect("env-check-consistency", nothing_missing)
    app.connect("env-merge-info", lambda app, env, docnames, other: said(env).update(said(other)))
    # The sentences are collected while the pages are read, so read all of them each time.
    app.connect("env-get-outdated", lambda app, env, added, changed, removed: env.found_docs)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
