#!/bin/bash
# Runs the hook of this repository in pre-commit, on one good zone and one bad zone.
set -eu
here=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
cd "$work"
git init -q .
cp "$here/tests/good.zone" good.zone
git add good.zone
pipx run pre-commit try-repo "$here" dns-zone-check --all-files
printf '$TTL 3600\n@ IN SOA ns1.example.com. admin.example.com. (1 7200 3600 1209600 3600)\n@ IN NS ns1.example.com.\n@ IN NS ns2.example.com.\nwww IN CNAME example.com.\nwww IN A 192.0.2.1\n' > bad.zone
git add bad.zone
code=0
pipx run pre-commit try-repo "$here" dns-zone-check --all-files > answer.txt || code=$?
cat answer.txt
test "$code" = 1
grep -q 'bad.zone:5:.*A name with a CNAME' answer.txt
echo "pre-commit: the good zone passes and the bad zone is refused"
