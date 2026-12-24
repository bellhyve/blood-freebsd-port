#!/usr/bin/env python3
"""Print the failing test names in saved suite logs, for known.txt. usage: known.py LOG..."""
import re, sys
src = open(__file__.replace("known.py", "nightly.py")).read()
exec(re.search(r'NAME = .*?return out\n', src, re.S).group(0))
print("\n".join(sorted({t for f in sys.argv[1:] for t in failures({f: open(f, errors="replace").read()})})))
