"""Choose the exports and STEP comparisons of ../.github/workflows/ci.yml that a change needs.

Usage:
    python3 scripts/select_checks.py [BASE]

Prints `grips=[...]` (Photon and Spark: both hands and the STEP comparison) and `one_piece=[...]`
as JSON lists for $GITHUB_OUTPUT. With BASE, only the models changed from it to HEAD; without it,
all. A model file affects only its own model and docs/ affects none, but any file not known here,
such as grips/common.scad, the fonts, the scripts and the workflows, selects every model.
"""

import json
import subprocess
import sys

from export import ONE_PIECE

GRIPS = ("photon", "spark")
MODELS = {f"grips/{model}.scad": model for model in (*GRIPS, *ONE_PIECE)}
# Files read by neither the exports nor the STEP comparison; the book and the lint always run.
NO_MODEL = ("AGENTS.md", "LICENSE", "README.md")


def changed_files(base):
    # Without rename detection, a rename lists both its old and its new path.
    diff = ["git", "diff", "--name-only", "--no-renames", "-z", base, "HEAD"]
    return subprocess.run(diff, check=True, stdout=subprocess.PIPE, text=True).stdout.split("\0")[:-1]


def select(files):
    everything = {*GRIPS, *ONE_PIECE}
    if not files:
        return everything
    selected = set()
    for path in files:
        if path in MODELS:
            selected.add(MODELS[path])
        elif path not in NO_MODEL and not path.startswith("docs/"):
            print(f"{path} may affect every model", file=sys.stderr)
            return everything
    return selected


def main():
    selected = select(changed_files(sys.argv[1]) if len(sys.argv) > 1 else [])
    for name, models in (("grips", GRIPS), ("one_piece", ONE_PIECE)):
        print(f"{name}={json.dumps([model for model in models if model in selected])}")


if __name__ == "__main__":
    main()
