# dotfiles

Terminal, editor and AI tool configs, plus install scripts, for **Ubuntu** and **macOS**.
Configs are symlinked from here into place, so editing either side edits the same file.
The exception is `~/.zshrc`, which each machine owns and which loads a shared base from here.

## New machine

```sh
# Ubuntu: sudo apt install -y git curl   |   macOS: xcode-select --install
git clone https://github.com/platonv/dotfiles.git ~/dotfiles
~/dotfiles/install.sh
```

Afterwards:
1. Set your name/email in `~/.gitconfig.local` (seeded from `git/gitconfig.local.example`).
2. Add SSH keys, then `gh auth login`.
3. Install what this machine needs on top: `./install.sh tool rust`, `./install.sh tool sdkman java scala`.

## Install steps

| Command | Does |
|---|---|
| `./install.sh` | packages → link → shell → desktop (not `tool`) |
| `./install.sh packages` | Homebrew/Linuxbrew + `packages/Brewfile`, apt base on Ubuntu, Ghostty/Zed/font on Ubuntu |
| `./install.sh shell` | creates `~/.zshrc` from the template **only if missing**, installs the core tools, sets zsh as login shell |
| `./install.sh link` | symlinks from `links.conf` |
| `./install.sh desktop` | GNOME settings (monospace font). Linux only |
| `./install.sh tool [name...]` | optional installers. No name lists them |

Every step is safe to re-run. Each tool has its own script in `scripts/install/`:

| Tool | Kind | Notes |
|---|---|---|
| `ohmyzsh` | core | oh-my-zsh + autosuggestions, syntax-highlighting, you-should-use, zsh-bat |
| `starship` | core | prompt. Brew if available, else the official installer to `~/.local/bin` |
| `nvm` | core | nvm + Node LTS |
| `claude-code` | core | Claude Code CLI |
| `herdr` | optional | herdr TUI, a terminal multiplexer for coding agents, to `~/.local/bin` |
| `rust` | optional | rustup. It adds `~/.cargo/env` to the machine's own shell files |
| `sdkman` | optional | SDKMAN, plus any candidates you pass (`java scala sbt`) |

Adding a tool means adding `scripts/install/<name>.sh`, with a `# [core]` or `# [optional]` description on line 2.
Core tools are listed in `CORE_TOOLS` in `install.sh`.

## zsh: shared base + per-machine zshrc

`~/.zshrc` is **not** a symlink. Each machine keeps its own and loads the shared base at the top:

```zsh
# ZSH_EXTRA_PLUGINS=(docker)        # optional, before the base
[[ -f "$HOME/dotfiles/zsh/base.zsh" ]] && source "$HOME/dotfiles/zsh/base.zsh"

# machine-specific config below: SDKMAN, conda, Android SDK, work stuff...
```

New machines get this from `zsh/zshrc.template`. On an existing machine, `install.sh` never edits
`~/.zshrc`. It only prints the line to add.

| File | Contents |
|---|---|
| `zsh/base.zsh` | entry point: `$EDITOR`, oh-my-zsh + plugins, starship |
| `zsh/path.zsh` | Homebrew/Linuxbrew, `~/.local/bin`, `~/bin`, `~/go/bin` |
| `zsh/tools.zsh` | nvm, zoxide (`z foo` to jump, `zi` to pick with fzf) |
| `zsh/aliases.zsh` | git aliases, `dot` / `dotup` |
| `zsh/claude.zsh` | `cw <task>`: Claude in a new git worktree |

Knobs to set before the source line: `ZSH_EXTRA_PLUGINS=(...)`, `DOTFILES_NO_STARSHIP=1`.

## Linked configs

| Repo path | Linked to |
|---|---|
| `git/gitconfig` (no identity; includes `~/.gitconfig.local`) | `~/.gitconfig` |
| `git/ignore` (global gitignore) | `~/.config/git/ignore` |
| `ghostty/config.ghostty` | `~/.config/ghostty/config.ghostty` |
| `starship/starship.toml` | `~/.config/starship.toml` |
| `herdr/config.toml` | `~/.config/herdr/config.toml` |
| `herdr/app-keys.linux.json` | `~/.config/herdr-app/keys.json` (Linux only) |
| `nvim/` (kickstart.nvim fork, `vim.pack`, Neovim ≥ 0.12) | `~/.config/nvim` |
| `zed/settings.json` | `~/.config/zed/settings.json` |
| `ai/claude/settings.json` | `~/.claude/settings.json` |

`links.conf` is the manifest. To add a config:
1. `mv ~/.config/foo/config ~/dotfiles/foo/config`
2. Add a line to `links.conf`: `foo/config  ~/.config/foo/config` (optional 3rd column: `linux` or `macos`)
3. Run `scripts/link.sh`. Use `scripts/link.sh --dry-run` to preview.

Anything `link.sh` would replace gets moved to `~/.dotfiles-backup/<timestamp>/` first.

## Look

- **Font:** JetBrains Mono (Nerd Font build) in Ghostty, Zed and the GNOME monospace setting.
- **Theme:** Catppuccin Mocha in Ghostty, nvim and starship.
- **Prompt:** starship with directory, git, language versions inside projects, and duration for slow commands.
  Cloud/k8s modules are left out on purpose, so account and cluster names don't end up in screenshots.

### Ghostty keys

| Keys | Action |
|---|---|
| `ctrl+shift+o` / `ctrl+shift+e` | split right / down (Ghostty defaults) |
| `ctrl+h/j/k/l` | move between splits |
| `ctrl+alt+shift+n` | new window (`ctrl+shift+n` goes to herdr) |
| `alt+.` | command palette |
| `ctrl+shift+f` | search scrollback |

On Linux, Ghostty unbinds its defaults on `ctrl+shift+t/w/n/p/enter`, `ctrl+tab`, `ctrl+,` and `alt+1..9` so herdr gets them.

### nvim keys

Leader is **Space**. Lost? Press **`<leader>?`** for a searchable list of every keymap, or press
`<leader>` and wait for the which-key popup. Inside the explorer or a Telescope picker, `?` shows its own keys.

| Keys | Action |
|---|---|
| `<leader>p` | find files (includes dotfiles, skips `.git`) |
| `<leader>f` | search text across the project (live grep). In visual mode: search the selection |
| `<leader>o` / `<leader>O` | symbols in file (LSP, falls back to Treesitter) / in workspace |
| `<leader>e` | file explorer (neo-tree), docked on the right, reveals the current file |
| `<leader><leader>` | open buffers |
| `<leader>s…` | more Telescope pickers: help, diagnostics, recent files, resume... |
| `<leader>w` | save |
| `<leader>cf` | format buffer (also runs on save) |
| `<leader>bd` / `<leader>bo` | close buffer / close all other buffers |
| `<leader>\|` or `<leader>\` / `<leader>-` | split right / down |
| `C-h/j/k/l` | move between splits |
| visual `J` / `K`, `<` / `>` | move lines, indent while keeping the selection |

Icons come from mini.icons and need a Nerd Font in the terminal. JetBrainsMono Nerd Font is installed by
`packages/` and set in Ghostty. Custom config lives in `nvim/lua/custom/plugins/` (`keymaps.lua`, `explorer.lua`).

Ghostty's own `ctrl+h/j/k/l` split navigation is `performable:`. Ghostty only takes the key
when it has a split in that direction, so in a single Ghostty pane the keys reach nvim.

## Claude Code in Herdr

[Herdr](https://herdr.dev) is the main way to run Claude Code sessions now. It keeps agents running after you
disconnect and shows which one is working, blocked or done. Install it with `./install.sh tool herdr`, then run `herdr`.

Keys copy the macOS Herdr app, with `ctrl+shift` where the Mac uses `cmd` (plain `ctrl+letter` stays
with the shell). The TUI (`herdr/config.toml`) and the Linux desktop app (`herdr/app-keys.linux.json`,
linked to `~/.config/herdr-app/keys.json`) share the map. Prefix is **`ctrl+a`**. `prefix ?` lists every binding.

| Keys | macOS app | Action |
|---|---|---|
| `ctrl+shift+t` / `ctrl+shift+w` | `⌘T` / `⌘W` | new / close tab |
| `ctrl+tab` / `ctrl+shift+tab`, `ctrl+1..9` | `⌃Tab`, `⌘1..9` | next / prev tab, jump to tab |
| `ctrl+shift+n`, `alt+1..9` | `⌘N`, `⌃1..9` | new space, jump to space |
| `ctrl+alt+]` / `ctrl+alt+[` | `⌘⌥]` / `⌘⌥[` | next / prev space |
| `ctrl+shift+]` / `ctrl+shift+[` | `⌘]` / `⌘[` | next / prev agent (the ones waiting for you sort first) |
| `ctrl+shift+d` / `ctrl+alt+shift+d` | `⌘D` / `⌘⇧D` | split right / down |
| `ctrl+alt+shift+w`, `ctrl+shift+enter` | `⌘⇧W`, `⌘⇧↩` | close / zoom pane |
| `alt+arrows` | `⌘⌥arrows` | move between panes (`prefix h/j/k/l` too, `prefix tab` = last pane) |
| `alt+shift+h/j/k/l` | | resize pane (TUI) / swap pane (app) |
| `ctrl+shift+b`, `ctrl+shift+p`, `ctrl+,`, `ctrl+shift+/` | `⌘B`, `⌘⇧P`, `⌘,`, `⌘/` | sidebar, goto/palette, settings, help |
| `F2` / `shift+F2` | same | rename tab / space |
| `prefix shift+g`, `prefix shift+o`, `prefix shift+k` | new / open / remove worktree space |
| `alt+g` | lazygit popup |
| `prefix q` | detach (everything keeps running) |
| `prefix d` / `prefix alt+g` | git changes in a sidebar / tab ([gitview](https://github.com/ChmaraX/herdr-gitview)) |
| `prefix f` / `prefix a` | nvim sidebar / open a file the agent touched ([herdr-nvim](https://github.com/ChmaraX/herdr-nvim)) |
| nvim: `<leader>ac`, `<leader>as` / `<leader>aS` | comment on code, then paste / submit the comments to an agent |

- **Plugins** are installed per machine: `herdr plugin install ChmaraX/herdr-gitview`, same for `herdr-nvim`.
  Check first that herdr-nvim's prebuilt binary supports your glibc. If it doesn't, the installer compiles it with
  cargo, which can use over 2 GB of RAM.
- **Skill:** teach Claude to control herdr with
  `mkdir -p ~/.claude/skills/herdr && herdr --skill > ~/.claude/skills/herdr/SKILL.md`. Repeat after updating herdr.
- **Session context:** a SessionStart hook (`ai/claude/hooks/session-context.sh`) tells each Claude which host and
  terminal (herdr, SSH) it runs in. Facts about one machine go in the untracked `~/.claude/host-context.md`.

- **Names:** `ai/claude/hooks/herdr-name.py` names spaces and tabs after the repo and the Claude session title.
  Names you set by hand are left alone.

Rules of thumb:
- **Parallel edits:** one worktree per task (`cw`, or a herdr worktree space). Never run two Claudes editing the same checkout.
- **Read-only fan-out** (research, review, running tests): subagents inside one session. Cheaper, and their noise stays out of the main session's context.
- `claude -w` only works in a git repo you've already trusted (run plain `claude` there once). On exit Claude asks whether to keep the worktree.

## Public repo: what stays out

This repo is public. Secrets, personal details, work info, and per-machine setup stay out of it.
They go in local files that git never sees:

| Local file | Purpose |
|---|---|
| `~/.zshrc` | everything machine-specific in the shell |
| `~/.gitconfig.local` | git identity, credential helper, `includeIf` for other identities |
| `~/.claude/host-context.md` | facts about this machine, added to every Claude Code session |
| `packages/Brewfile.local` | extra packages for one machine (gitignored) |
| `~/.config/dotfiles/blocklist` | words the leak check must reject |

**Leak check:** `.githooks/pre-commit` runs `scripts/check-leaks.sh` before every commit.
It looks for token/key patterns and private IPs, runs [gitleaks](https://github.com/gitleaks/gitleaks)
if installed, and matches against the private blocklist. Scan the whole repo with
`scripts/check-leaks.sh --all`.
