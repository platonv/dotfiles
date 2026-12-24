#!/usr/bin/env bash
# Claude Code SessionStart hook: tell the agent where it is running (host, herdr / tmux / ssh,
# neighbouring terminals). Whatever this prints is added to the session's context, so keep it
# short. Wired up in ai/claude/settings.json, which is shared between machines: detect, don't assume.
# Machine-specific facts go in ~/.claude/host-context.md (untracked), printed as is.
# Never fails or blocks session start.

cat >/dev/null 2>&1   # drain the hook's JSON input

# macOS has no timeout(1)
limit() { if command -v timeout >/dev/null 2>&1; then timeout 2 "$@"; else "$@"; fi; }

echo "Session environment (snapshot from session start; re-check before relying on it):"
line="- Host: $(hostname -s 2>/dev/null || echo unknown) ($(uname -s))"
if [ -r /proc/meminfo ]; then
  line="$line. RAM: $(awk '/^MemTotal/{t=$2} /^MemAvailable/{a=$2} END{printf "%.1f GB total, %.1f GB available", t/1048576, a/1048576}' /proc/meminfo)"
fi
echo "$line"
[ -r "$HOME/.claude/host-context.md" ] && cat "$HOME/.claude/host-context.md"

if [ "${HERDR_ENV:-}" = 1 ]; then
  echo "- Runtime: herdr TUI pane ${HERDR_PANE_ID:-?} (workspace ${HERDR_WORKSPACE_ID:-?}). Control it with the herdr skill."
elif [ -n "${TMUX:-}" ]; then
  where=$(limit tmux display-message -p -t "${TMUX_PANE:-}" 'session "#S", window "#W"' 2>/dev/null)
  echo "- Runtime: tmux${where:+, $where}"
elif [ -n "${HC_TERMINAL_ID:-}" ]; then
  me=$(limit hc get "$HC_TERMINAL_ID" --json 2>/dev/null </dev/null |
    jq -r '"\"\(.name // "unnamed")\", space \(.labels["herdr.space"] // "unknown")"' 2>/dev/null)
  echo "- Runtime: herdr-core terminal $HC_TERMINAL_ID${me:+ $me}. It keeps running when the user disconnects; they may be reading on the Herdr phone app."
  others=$(limit hc ls --json 2>/dev/null </dev/null |
    jq -r --arg me "$HC_TERMINAL_ID" '[.terminals[] | select(.address != $me and .agent == "claude-code") | "\(.address) \(.name // "unnamed") (\(.status // "unknown"))"] | join(", ")' 2>/dev/null)
  [ -n "$others" ] && echo "- Other Claude terminals: $others"
  echo "- To look at another terminal use the herdr MCP (if connected) or \`hc read <id>\`. Don't send to, interrupt or close terminals you didn't start unless the user asks. The herdr skill is for the TUI only, not for this terminal."
elif [ -n "${SSH_CONNECTION:-}" ]; then
  echo "- Runtime: plain SSH shell, not in herdr or tmux. The session ends if the connection drops."
else
  echo "- Runtime: not in herdr or tmux (local terminal, IDE, remote control or a headless run)."
fi
exit 0
