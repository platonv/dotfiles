#!/usr/bin/env python3
"""Claude Code hook: name herdr spaces and tabs after what the session is working on.

Claude publishes a short session title as the terminal title; herdr exposes it. This copies it to:
  - tab name:   the session title
  - space name: the git repo name; the session title when not in a repo or in a linked worktree
                (herdr already groups those under their repo)
  - $task:      space metadata (session title), shown under the repo name in the TUI sidebar
Only the first tab names the space. Names you set by hand are never overwritten.

Works in the herdr TUI and in herdr-core (`hc`, the phone and desktop apps), where spaces live in
the shared document "herdr-app". There it only fills in blank names and updates its own.

Wired to UserPromptSubmit and Stop (async) in ai/claude/settings.json. No-op outside herdr.
Never fails the hook; HERDR_NAME_DEBUG=1 shows errors. State: ~/.local/state/herdr-name/
"""
import fcntl
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

MAX = 34
GENERIC = re.compile(r"(claude( code)?)?|\S+@\S+:.*", re.I)  # no title yet, or the shell's
CORE_DOC = os.environ.get("HERDR_NAME_DOC", "herdr-app")


def run_json(*cmd, stdin=""):
    r = subprocess.run(cmd, input=stdin, capture_output=True, text=True, timeout=5)
    if r.returncode:
        raise RuntimeError(r.stderr.strip())
    return json.loads(r.stdout) if r.stdout.strip() else {}


def herdr(*args):
    return run_json("herdr", *args).get("result", {})


def core(method, **params):
    req = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    return run_json("hc", "connect", stdin=json.dumps(req) + "\n")


def shorten(s):
    s = " ".join(s.split())
    if len(s) <= MAX:
        return s
    return s[: MAX - 1].rsplit(" ", 1)[0].rstrip(" ,.:;-") + "…"


def repo_name(cwd):
    """Main repo's folder name, also from inside a linked worktree."""
    r = subprocess.run(
        ["git", "-C", cwd, "rev-parse", "--path-format=absolute", "--git-common-dir"],
        capture_output=True, text=True, timeout=5)
    if r.returncode:
        return None
    p = Path(r.stdout.strip())
    p = p.parent if p.name == ".git" else p
    return None if p == Path.home() else p.name


def wait_for_title(read, wait):
    """Poll read() -> (info, title) until Claude has titled the session."""
    deadline = time.time() + wait
    while True:
        info, title = read()
        title = re.sub(r"^[^\w(\[\"']+", "", title or "").strip()
        if not GENERIC.fullmatch(title):
            return info, shorten(title)
        if time.time() >= deadline:
            return info, None
        time.sleep(2)


class Names:
    """Names this hook gave, so hand-made ones can be told apart. Locked while open."""

    def __init__(self, key):
        d = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "herdr-name"
        d.mkdir(parents=True, exist_ok=True)
        self.f = open(d / f"{key}.json", "a+")

    def __enter__(self):
        fcntl.flock(self.f, fcntl.LOCK_EX)
        self.f.seek(0)
        try:
            self.auto = json.loads(self.f.read() or "{}")
        except ValueError:
            self.auto = {}
        return self

    def __exit__(self, *_):
        self.f.seek(0)
        self.f.truncate()
        json.dump(self.auto, self.f)
        self.f.close()

    def ours(self, target, current, defaults):
        return current in defaults or current == self.auto.get(target)


def name_tui(pane_id, wait):
    def read():
        pane = herdr("pane", "get", pane_id)["pane"]
        return pane, pane.get("terminal_title_stripped")

    pane, title = wait_for_title(read, wait)
    if not title:
        return
    ws_id, tab_id = pane["workspace_id"], pane["tab_id"]
    cwd = pane.get("cwd") or os.getcwd()
    repo = repo_name(cwd)
    session = os.path.basename(os.path.dirname(os.environ.get("HERDR_SOCKET_PATH", "")))

    with Names(session or "default") as names:
        def rename(kind, target, current, new, defaults):
            if names.ours(target, current, defaults):
                if current != new:
                    herdr(kind, "rename", target, new)
                names.auto[target] = new

        tabs = herdr("tab", "list", "--workspace", ws_id)["tabs"]
        tab = next(t for t in tabs if t["tab_id"] == tab_id)
        rename("tab", tab_id, tab["label"], title, {str(tab["number"])})

        if tab["number"] == min(t["number"] for t in tabs):
            ws = herdr("workspace", "get", ws_id)["workspace"]
            linked = (ws.get("worktree") or {}).get("is_linked_worktree")
            by_repo = repo and not linked
            rename("workspace", ws_id, ws["label"], repo if by_repo else title,
                   {"~", os.path.basename(cwd), repo})
            task = ["--token", f"task={title}"] if by_repo else ["--clear-token", "task"]
            herdr("workspace", "report-metadata", ws_id, "--source", "herdr-name", *task)


def has_terminal(node, address):
    if isinstance(node, dict):
        return node.get("terminal") == address or any(has_terminal(v, address) for v in node.values())
    return isinstance(node, list) and any(has_terminal(v, address) for v in node)


def name_core(terminal, wait):
    def read():
        info = run_json("hc", "get", terminal, "--json")
        return info, info.get("title")

    info, title = wait_for_title(read, wait)
    if not title:
        return
    repo = repo_name(info.get("cwd") or os.getcwd())

    with Names("core") as names:
        for _ in range(3):  # doc.set is refused if an app changed the document meanwhile
            doc = core("doc.get", name=CORE_DOC)["result"]
            renamed = {}
            for space in (doc["value"] or {}).get("spaces", []):
                for i, tab in enumerate(space["tabs"]):
                    if not has_terminal(tab, info["address"]):
                        continue
                    todo = [(tab, title)] + ([(space, repo or title)] if i == 0 else [])
                    for item, new in todo:
                        if names.ours(item["id"], item.get("name") or "", {""}):
                            if item.get("name") != new:
                                item["name"] = new
                                renamed[item["id"]] = new
            if not renamed:
                return
            reply = core("doc.set", name=CORE_DOC, value=doc["value"], version=doc["version"])
            if "error" not in reply:
                names.auto.update(renamed)
                return
        raise RuntimeError(reply["error"])


def main():
    try:
        event = json.load(sys.stdin).get("hook_event_name")
    except ValueError:
        event = None
    # The title of a new session appears a few seconds after the first prompt.
    wait = 25 if event == "UserPromptSubmit" else 0
    if os.environ.get("HERDR_ENV") == "1" and os.environ.get("HERDR_PANE_ID"):
        name_tui(os.environ["HERDR_PANE_ID"], wait)
    elif os.environ.get("HC_TERMINAL_ID"):
        name_core(os.environ["HC_TERMINAL_ID"], wait)


try:
    main()
except Exception:
    if os.environ.get("HERDR_NAME_DEBUG"):
        raise
sys.exit(0)
