#!/usr/bin/env python3
"""Settle merge conflicts where our side only added FreeBSD to an operating-system check.

A conflict is settled only when our text is exactly what one of the rules below makes of the common
base. Upstream's new text then gets the same rules. Everything else is left for the merge agent.
usage: spelling.py FILE...   (run in the checkout; conflicts must be in diff3 style)
"""
import re, sys

UNIX = "std.os.target() is .Linux | .MacOs | .FreeBsd"
HUNK = re.compile(r"^<<<<<<< [^\n]*\n(.*?)^\|{7}[^\n]*\n(.*?)^=======\n(.*?)^>>>>>>> [^\n]*\n", re.S | re.M)
PAIR = r"(?:std\.os\.Os)?\.Linux \| (?:std\.os\.Os)?\.MacOs\b(?! \|)"

NUMBERS = [(r"std\.os\.target_os\(\) (?:>= 2|> 1)(?:u8)?\b", f"!({UNIX})"),
           (r"std\.os\.target_os\(\) (?:< 2|<= 1)(?:u8)?\b", UNIX),
           (r"std\.os\.target_os\(\) (?:>= 3|> 2)(?:u8)?\b", "std.os.target() is .Wasm")]
NAMES = [(rf"std\.os\.target\(\) is {PAIR}", UNIX)]
EITHER = [(r"std\.os\.target_os\(\) == 1(?:u8)? \|\| std\.os\.linux\(\)", UNIX),
          (r"std\.os\.linux\(\) \|\| std\.os\.target_os\(\) == 1(?:u8)?\b", UNIX),
          (r"std\.os\.linux\(\) \|\| std\.os\.target\(\) is \.MacOs\b(?! \|)", UNIX)]
NOT_UNIX = [(r"std\.os\.target_os\(\) (?:>= 2|> 1)(?:u8)?\b", "std.os.target() is .Windows | .Wasm")]
ATTRS = [(r'os: "linux", os: "macos"(?!,)', 'os: "linux", os: "macos", os: "freebsd"')]
ARMS = [(r"^(\s*)\.Linux \| \.MacOs =>", r"\1.Linux | .MacOs | .FreeBsd =>")]
CHECKS = [NUMBERS + NAMES + EITHER, NOT_UNIX + NUMBERS[1:] + NAMES + EITHER]  # the two ways we write them
LISTS = [ATTRS, ARMS]                                                      # may leave FreeBSD out on purpose


def apply(rules, text):
    for pat, to in rules:
        text = re.sub(pat, to, text, flags=re.M)
    return text


def settle(ours, base, theirs):
    """The merged text, or None when the rules do not explain our side."""
    lists = [r for r in sum(LISTS, []) if re.search(r[0], base, re.M)]
    for rules in [c + lists for c in CHECKS]:
        if apply(rules, base) == ours:
            new = apply(rules, theirs)
            # A list upstream has just added: whether FreeBSD belongs in it is the agent's call.
            return None if any(re.search(r[0], new, re.M) for r in sum(LISTS, [])) else new
    return None


def settle_file(path):
    """Settle what the rules explain in one file. Returns (settled, left)."""
    with open(path, newline="") as f:
        text = f.read()
    n = [0, 0]

    def one(m):
        got = settle(*m.groups())
        n[got is None] += 1
        return m.group(0) if got is None else got
    new = HUNK.sub(one, text)
    if n[0]:
        with open(path, "w", newline="") as f:
            f.write(new)
    return tuple(n)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(*settle_file(p), p)
