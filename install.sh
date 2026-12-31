#!/bin/sh
# Installs Capillary for the current user. "./install.sh remove" takes it out again.
# Claude Code, Codex and their settings are not touched either way.
set -eu
cd "$(dirname "$0")"
bin=$HOME/.local/bin/capillary
data=${XDG_DATA_HOME:-$HOME/.local/share}/capillary

if [ "${1:-}" = remove ]; then
    rm -f "$bin"
    echo "Removed Capillary."
    # Saved tasks may still be wanted, and copies can hold work that was never applied.
    if [ -d "$data" ]; then echo "Your saved tasks are still in $data. Delete that folder if you do not want them."; fi
    exit
fi

[ -x build/capillary ] || { echo "Build it first: ./build.sh" >&2; exit 1; }
mkdir -p "$(dirname "$bin")"
# A new file rather than a rewrite, so a running copy is not disturbed.
cp build/capillary "$bin.new" && mv "$bin.new" "$bin"
echo "Installed Capillary in $bin."
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) echo "Add $HOME/.local/bin to your PATH to start it by name." ;; esac
"$bin" check || true
