#!/bin/sh
# Builds Capillary into build/capillary.
set -eu
cd "$(dirname "$0")"
blood=$(command -v blood || echo "$HOME/.blood/bin/blood")
[ -x "$blood" ] || { echo "Blood is missing. See https://github.com/anomalyco/blood" >&2; exit 1; }
for tool in clang ld.lld; do
    command -v $tool >/dev/null || { echo "$tool is missing. On Fedora: sudo dnf install clang lld. On Debian and Ubuntu: sudo apt install clang lld" >&2; exit 1; }
done
mkdir -p build
"$blood" build -o build/capillary
