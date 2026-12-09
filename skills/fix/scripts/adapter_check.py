"""adapter_check: the vendor adapters are the only vendor-specific facts. Check each row of skills/kit/specs/vendors/adapters.csv against the files it names.

  python3 adapter_check.py        one line per host: ok or what is wrong (exit 1 when any host fails)
A host that expands imports reaches the Super Human through its imports. A host that reads raw must hold it in the instruction file itself, under its size cap.
`verified` is `transcripts` when saved sessions show the behavior and `declared` when only a vendor spec says so: nothing is called verified that no run showed. Stdlib.
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
KEY = "Super Human"


def rows(path):
    return list(csv.DictReader(Path(path).read_text().splitlines()))


def expand(root, name, seen=None):
    seen = set() if seen is None else seen
    p = Path(root) / name
    if name in seen or not p.is_file():
        return ""
    seen.add(name)
    out = []
    for line in p.read_text().splitlines():
        m = re.match(r"^@(\S+)\s*$", line)
        out.append(expand(root, m.group(1), seen) if m else line)
    return "\n".join(out)


def check(row, root=ROOT):
    root = Path(root)
    f = root / row["instruction_file"]
    if not f.is_file():
        return False, f"{row['instruction_file']} does not exist"
    if row["hook_file"] and not row["hook_file"].startswith("~") and not (root / row["hook_file"]).is_file():
        return False, f"{row['hook_file']} does not exist"
    if row["imports"] == "expand":
        text = expand(root, row["instruction_file"])
    else:
        text = f.read_text()
        cap = int(row["size_cap_kib"] or 0)
        if cap and f.stat().st_size > cap * 1024:
            return False, f"{row['instruction_file']} is {f.stat().st_size} bytes, over the {cap} KiB cap"
    if KEY not in text:
        return False, f"the loaded text never names the {KEY}"
    return True, f"{row['instruction_file']} loads the {KEY} ({row['imports']}, {row['verified']})"


def main():
    bad = 0
    for row in rows(ROOT / "skills/kit/specs/vendors/adapters.csv"):
        ok, why = check(row)
        print(f"{'ok  ' if ok else 'FAIL'}: {row['host']:15} {why}")
        bad += not ok
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
