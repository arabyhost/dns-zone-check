# Check every change before it goes live

The command ends with 1 when a file has an error, and with 0 when there are only warnings or nothing. So it can stand in front of anything that publishes a
zone.

## In a script

% fresh
% run: mkdir -p zones && cp $TRY/../docs/example.zone zones/example.com.zone
```{code-block} shell
:caption: publish.sh

#!/bin/sh
set -e                          # stop at the first command that fails
dns-zone-check zones/*.zone
echo "Here you copy the zones and reload the name server."
```

```console
$ sh publish.sh > /dev/null; echo "ended with $?"
ended with 1
```

With `set -e` nothing after the check runs.

## In GitHub Actions

% skip: runs only on GitHub
```yaml
name: Zones
on: [push, pull_request]
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - run: pipx run dns-zone-check zones/*.zone
```

`pipx` is installed on GitHub's machines, so there is nothing to set up. To see the mistakes beside the lines of a pull request, let sed write them the way
GitHub reads them:

% skip: the same command is tried below
```yaml
      - run: |
          pipx run dns-zone-check zones/*.zone > found.txt || code=$?
          sed -E 's/^([^:]+):([0-9]+):([0-9]+): (error|warning): /::\4 file=\1,line=\2,col=\3::/' found.txt
          exit ${code:-0}
```

This turns a line into:

```console
$ dns-zone-check zones/*.zone | sed -E 's/^([^:]+):([0-9]+):([0-9]+): (error|warning): /::\4 file=\1,line=\2,col=\3::/' | head -1
::error file=zones/example.com.zone,line=9,col=22::The dot at the end is missing, so DNS reads mail.example.com.example.com.
```

GitHub can also keep the mistakes under *Security › Code scanning*, and show there which ones are new. For that it reads a SARIF report:

% skip: runs only on GitHub
```yaml
permissions:
  contents: read
  security-events: write
steps:
  - uses: actions/checkout@v7
  - run: pipx run dns-zone-check --format sarif zones/*.zone > zones.sarif
    continue-on-error: true
  - uses: github/codeql-action/upload-sarif@v4
    with:
      sarif_file: zones.sarif
```

## In MegaLinter

[MegaLinter](https://megalinter.io/) runs many checkers over a repository and writes one report. This plugin adds the zones to it. Name it in
`.mega-linter.yml`:

% skip: runs only in MegaLinter
```yaml
PLUGINS:
  - https://raw.githubusercontent.com/arabyhost/dns-zone-check/main/mega-linter-plugin-dns-zone-check/dns-zone-check.megalinter-descriptor.yml
```

Put the hash of a commit in the place of `main`, and nothing changes until you change it. The plugin installs one fixed version of the command, and it
reads a file when both are true:

- The name ends with `.zone` or `.db`, or begins with `db.` or `zone.`.
- The text has a SOA record, or a line with `$ORIGIN` or `$TTL`. So a database with the ending `.db` is left alone.

An error fails the run, a warning does not. If MegaLinter writes a SARIF report, the mistakes are in it with their line and column, and GitHub can show
them beside the code. To look at some folders only:

% skip: runs only in MegaLinter
```yaml
DNS_ZONE_CHECK_FILTER_REGEX_INCLUDE: "(zones/)"
```

## Before each commit

Git runs a program of this name before each commit, if the file is executable:

```{code-block} shell
:caption: .git/hooks/pre-commit

#!/bin/sh
git diff --cached --name-only --diff-filter=ACM -- '*.zone' | while read -r file; do
    git show ":$file" | dns-zone-check - || { echo "in $file"; exit 1; }
done
```

It checks what you are about to commit, which can differ from the file on your disk.

% run: git init -q . && git config user.name you && git config user.email you@example.com
```console
$ chmod +x .git/hooks/pre-commit
$ git add zones/example.com.zone
$ git commit -m "New mail server"
-:9:22: error: The dot at the end is missing, so DNS reads mail.example.com.example.com.
...
in zones/example.com.zone
```

### With pre-commit

[pre-commit](https://pre-commit.com/) installs such checks for everybody who works on a repository. In `.pre-commit-config.yaml`:

% skip: tried in the tests of the repository
```yaml
repos:
  - repo: https://github.com/arabyhost/dns-zone-check
    rev: 1.1.0
    hooks:
      - id: dns-zone-check
        files: ^zones/        # without this line: every file that ends with .zone
```

## With warnings as errors

A warning does not change how the command ends. To stop on warnings as well, ask whether it said anything:

```console
$ test -z "$(dns-zone-check zones/*.zone)" || echo "not clean"
not clean
```

## Then ask your name server

A name server has a check of its own, such as `named-checkzone` of BIND. It knows the form of every record type, and it does not read what a text record says:

```{code-block} none
:caption: zones/mail-only.zone

$ORIGIN example.com.
$TTL 3600
@  IN SOA ns1.example.net. hostmaster.example.com. 7 7200 3600 1209600 3600
@  IN NS  ns1.example.net.
@  IN NS  ns2.example.net.
@  IN TXT "v=spf1 mx ~all"
@  IN TXT "v=spf1 include:news.example.net ~all"
```

```console
$ named-checkzone example.com zones/mail-only.zone
zone example.com/IN: loaded serial 7
OK
$ dns-zone-check zones/mail-only.zone
zones/mail-only.zone:7:1: error: There may be only one SPF record for a name. With two, receivers use neither.
```

So use both.
