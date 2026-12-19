"""`supreme-lead`: the template's generator, installed as a command.

    uvx --from git+https://github.com/Techcatchers/Supreme-Lead supreme-lead new --name demo
    supreme-lead new [flags]      # the same flags as `python3 init_project.py`
    supreme-lead --questions      # every question, as JSON, for a coding agent

`new` is optional: `supreme-lead [flags]` is the same. The selftest runs from a clone, beside the
template's own CI and docs, which the command doesn't carry.
"""

import sys
from pathlib import Path


def main() -> int:
    args = sys.argv[1:]
    if args[:1] == ["new"]:
        args = args[1:]
    if "--selftest" in args:
        sys.stderr.write("The selftest runs from a clone: python3 init_project.py --selftest\n")
        return 2
    # init_project.py imports its neighbours (ask.py, rules.py, design.py) by name, as it does in a clone.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import init_project  # noqa: PLC0415

    sys.argv = ["supreme-lead", *args]
    return init_project.main()
