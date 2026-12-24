#!/usr/bin/env bash
# [optional] herdr TUI: terminal workspaces for coding agents. Run: ./install.sh tool herdr
# Installs the binary to ~/.local/bin. Config: herdr/config.toml (links.conf). Plugins are installed
# by hand (see README), because some of them compile from source when no prebuilt binary fits.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../lib.sh"

if has herdr; then
  ok "$(herdr --version 2>/dev/null | head -1) (update with: herdr update)"
else
  info "installing herdr"
  curl -fsSL https://herdr.dev/install.sh | sh
fi
