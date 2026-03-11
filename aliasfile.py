#!/usr/bin/env python3
"""aliasfile - Shell alias manager (list, add, search, export).

Single-file, zero-dependency CLI.
"""

import sys
import argparse
import os
import re

SHELL_RC = {
    "bash": os.path.expanduser("~/.bashrc"),
    "zsh": os.path.expanduser("~/.zshrc"),
    "fish": os.path.expanduser("~/.config/fish/config.fish"),
}


def detect_shell():
    shell = os.environ.get("SHELL", "")
    if "zsh" in shell: return "zsh"
    if "fish" in shell: return "fish"
    return "bash"


def get_aliases(rc_path):
    aliases = []
    if not os.path.exists(rc_path): return aliases
    with open(rc_path) as f:
        for i, line in enumerate(f, 1):
            m = re.match(r"^\s*alias\s+([^=]+)=['\"]?(.+?)['\"]?\s*$", line.strip())
            if m:
                aliases.append({"name": m.group(1), "command": m.group(2), "line": i})
    return aliases


def cmd_list(args):
    shell = args.shell or detect_shell()
    rc = SHELL_RC.get(shell, SHELL_RC["bash"])
    aliases = get_aliases(rc)
    if not aliases:
        print(f"  No aliases in {rc}"); return
    for a in sorted(aliases, key=lambda x: x["name"]):
        print(f"  {a['name']:20s} → {a['command']}")
    print(f"\n  {len(aliases)} aliases in {rc}")


def cmd_search(args):
    shell = args.shell or detect_shell()
    rc = SHELL_RC.get(shell, SHELL_RC["bash"])
    aliases = get_aliases(rc)
    q = args.query.lower()
    found = [a for a in aliases if q in a["name"].lower() or q in a["command"].lower()]
    for a in found:
        print(f"  {a['name']:20s} → {a['command']}")
    if not found:
        print(f"  No aliases matching '{args.query}'")


def cmd_add(args):
    shell = args.shell or detect_shell()
    rc = SHELL_RC.get(shell, SHELL_RC["bash"])
    line = f'alias {args.name}="{args.command}"\n'
    with open(rc, "a") as f:
        f.write(line)
    print(f"  Added to {rc}: alias {args.name}=\"{args.command}\"")
    print(f"  Run: source {rc}")


def cmd_export(args):
    shell = args.shell or detect_shell()
    rc = SHELL_RC.get(shell, SHELL_RC["bash"])
    aliases = get_aliases(rc)
    for a in sorted(aliases, key=lambda x: x["name"]):
        print(f'alias {a["name"]}="{a["command"]}"')


def main():
    p = argparse.ArgumentParser(prog="aliasfile", description="Shell alias manager")
    p.add_argument("-s", "--shell", choices=["bash", "zsh", "fish"])
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("list", aliases=["ls"], help="List aliases")
    s = sub.add_parser("search", help="Search aliases"); s.add_argument("query")
    s = sub.add_parser("add", help="Add alias"); s.add_argument("name"); s.add_argument("command")
    sub.add_parser("export", help="Export aliases")
    args = p.parse_args()
    if not args.cmd: args.cmd = "ls"
    cmds = {"list": cmd_list, "ls": cmd_list, "search": cmd_search, "add": cmd_add, "export": cmd_export}
    return cmds[args.cmd](args) or 0


if __name__ == "__main__":
    sys.exit(main())
