"""Turn a MakeCode Python program into a .mkcd file that MakeCode can import.

    python tools/make_mkcd.py makecode/first_breadboard.py

writes makecode/first_breadboard.mkcd next to it. In MakeCode (makecode.microbit.org): Import -> Import File,
pick the .mkcd. The project opens in Python; switch to Blocks to see the blocks.

What a .mkcd file is (read from MakeCode's own source, github.com/microsoft/pxt, webapp/src/app.tsx):
MakeCode's own "save" makes them LZMA-compressed, but on import, if the file starts with "{", MakeCode reads it
as plain JSON. So we write plain JSON, shaped like this:

    {
      "meta":   {"cloudId": "pxt/microbit", "editor": "pyprj", "name": "<project name>"},
      "source": "<a JSON string: file name -> file text, for main.py, main.ts, main.blocks, pxt.json, README.md>"
    }

"editor": "pyprj" means "a Python project": MakeCode makes main.ts and the blocks from main.py itself.
Plain Python 3, nothing to install.
"""

import json
import sys
from pathlib import Path


def make_mkcd(py_path: Path, name: str) -> dict:
    program = py_path.read_text(encoding="utf-8")
    pxt_json = {
        "name": name,
        "description": "",
        "dependencies": {"core": "*", "radio": "*", "microphone": "*"},
        "files": ["main.blocks", "main.ts", "README.md", "main.py"],
        "preferredEditor": "pyprj",
    }
    files = {
        "main.py": program,
        "main.ts": "",       # MakeCode rebuilds this from main.py
        "main.blocks": "",   # and this, when you switch to Blocks
        "README.md": "",
        "pxt.json": json.dumps(pxt_json, indent=4),
    }
    return {
        "meta": {"cloudId": "pxt/microbit", "editor": "pyprj", "name": name},
        "source": json.dumps(files, indent=2),
    }


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python tools/make_mkcd.py makecode/<program>.py")
    py_path = Path(sys.argv[1])
    name = py_path.stem.replace("_", " ")
    out_path = py_path.with_suffix(".mkcd")
    project = make_mkcd(py_path, name)
    out_path.write_text(json.dumps(project, indent=2), encoding="utf-8", newline="\n")
    print(f"wrote {out_path}  (MakeCode: Import -> Import File)")


if __name__ == "__main__":
    main()
