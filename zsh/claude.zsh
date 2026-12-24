# Claude Code helpers. Sourced by base.zsh. See README "Claude Code in Herdr".

# cw <task> [claude args...]: start Claude on <task> in its own git worktree:
# <repo>/.claude/worktrees/<task>, branch worktree-<task>. On exit Claude asks whether to keep it.
cw() {
  if [[ ! "$1" =~ ^[A-Za-z0-9._-]+$ ]]; then
    echo "usage: cw <task-name> [claude args...]  (name: letters, digits, . _ -)" >&2
    return 1
  fi
  local task="$1"; shift
  claude -w "$task" -n "$task" "$@" && return 0
  echo "claude -w failed. Usually: not a git repo, or not trusted yet (run plain 'claude' here once)." >&2
  return 1
}
