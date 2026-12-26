#!/bin/bash
# Runs the plugin in MegaLinter's own image, with the package built from this checkout, on one good zone and one bad zone.
set -eu
image=${1:-ghcr.io/oxsecurity/megalinter-ci_light:v10}
here=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
pip wheel -q --no-deps -w "$work/pkg" "$here"
wheel=$(basename "$work"/pkg/*.whl)
mkdir -p "$work/zones" "$work/mega-linter-plugin-dns-zone-check"
name=mega-linter-plugin-dns-zone-check/dns-zone-check.megalinter-descriptor.yml
sed "s#\"dns-zone-check==[0-9.]*\"#/tmp/lint/pkg/$wheel#" "$here/$name" > "$work/$name"
grep -q "/tmp/lint/pkg/$wheel" "$work/$name"
cp "$here/tests/good.zone" "$work/zones/good.zone"
printf '$TTL 3600\n@ IN SOA ns1.example.com. admin.example.com. (1 7200 3600 1209600 3600)\n@ IN NS ns1.example.com.\n@ IN NS ns2.example.com.\nwww IN CNAME example.com.\nwww IN A 192.0.2.1\n' > "$work/zones/db.example.com"
printf 'SQLite format 3\000\001\002\377\376' > "$work/zones/cache.db"
cat > "$work/.mega-linter.yml" <<C
PLUGINS: [file://mega-linter-plugin-dns-zone-check/dns-zone-check.megalinter-descriptor.yml]
ENABLE_LINTERS: [DNS_ZONE_CHECK]
SARIF_REPORTER: ${SARIF:-false}
VALIDATE_ALL_CODEBASE: true
C
run() {
  code=0
  docker run --rm -v "$work:/tmp/lint" -e DEFAULT_WORKSPACE=/tmp/lint "$image" > "$work/$1.log" 2>&1 || code=$?
  tail -45 "$work/$1.log"
  echo "== $1: exit $code"
}
run bad
test "$code" = 1
grep -rq "A name with a CNAME" "$work/megalinter-reports" "$work/bad.log"
if [ "${SARIF:-false}" = true ]; then
  python3 "$here/tests/sarif.py" "$work/megalinter-reports/megalinter-report.sarif"
fi
sudo rm -rf "$work/megalinter-reports" "$work/zones/db.example.com"
run good
test "$code" = 0
echo "MegaLinter: the bad zone fails the run and the good zone passes"
