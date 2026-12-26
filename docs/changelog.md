# Changes

## 1.1.0

27 December 2026. The checks are the same. New around them:

- `--format sarif` writes the findings for GitHub code scanning and other programs, and `--version` says the version.
- A hook for [pre-commit](howto/before-deploy.md#with-pre-commit) and a plugin for [MegaLinter](howto/before-deploy.md#in-megalinter).

## 1.0.4

26 December 2026. Four answers were wrong:

- A record that allows the reports of another domain, `example.org._report._dmarc TXT "v=DMARC1;"`, was called misplaced. So was a DMARC policy at
  a wildcard name.
- An SPF record that is in the zone twice was counted as two SPF records. For DNS it is one, and only the repetition is told now.
- After `all`, and for `redirect` beside it, receivers ask nothing. These lookups are no longer counted.
- A name without its dot was reported once for each record that shares the line's name. Now it is told once.

## 1.0.3

26 December 2026. Installs with `pip install dns-zone-check`. The checks are the same.

## 1.0.2

24 December 2026. The command line as a snap, and a clearer `--help`.

## 1.0.1

23 December 2026. Names after a second `$ORIGIN` are read as DNS reads them.

## 1.0.0

23 December 2026. The first version: the checks, the command, and the package for Sublime Text.
