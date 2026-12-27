"""Check landing page fields files against a CMS template's fields table.

Usage: python -I check_fields.py <client folder> <template name> <fields.json> [...]

Reads <client folder>/wiki/cms-templates.md, finds the section whose heading
contains the template name, parses its fields table
(| field | shows | Harry Dry part | type | max chars | required |) and checks
each fields file: required fields filled, max chars kept, no [fill] left,
no field the template does not have. Stdlib only. Exits 1 on any fail.
"""
import json
import sys
from pathlib import Path


def read_template(client: Path, name: str) -> dict:
    text = (client / "wiki" / "cms-templates.md").read_text(encoding="utf-8")
    fields, inside, header = {}, False, None
    for line in text.splitlines():
        if line.startswith("## "):
            inside = name.lower() in line.lower()
            header = None
            continue
        if not inside or not line.strip().startswith("|"):
            continue
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if set(cells[0]) <= set("-: "):
            continue
        row = dict(zip(header, cells))
        limit = row.get("max chars", "")
        fields[row["field"]] = {
            "max": int(limit) if limit.isdigit() else None,
            "required": row.get("required", "").lower() in ("yes", "y", "true"),
        }
    if not fields:
        sys.exit(f"No fields table found for template '{name}' in wiki/cms-templates.md")
    return fields


def check(spec: dict, path: Path) -> int:
    data = json.loads(path.read_text(encoding="utf-8"))
    values = data.get("fields", {})
    fails = 0
    print(f"\n{path.name} (persona: {data.get('persona', '?')})")
    for field, rule in spec.items():
        value = values.get(field)
        if isinstance(value, list):
            text = "\n".join(str(v) for v in value)
        else:
            text = str(value or "")
        n = len(text)
        if not value:
            status = "MISSING" if rule["required"] else "empty, optional"
            fails += rule["required"]
        elif "[fill]" in text:
            status, fails = "FILL LEFT", fails + 1
        elif rule["max"] and n > rule["max"]:
            status, fails = f"TOO LONG by {n - rule['max']}", fails + 1
        else:
            status = "pass"
        limit = rule["max"] if rule["max"] else "-"
        print(f"  {field:<22} {n:>4}/{limit:<4} {status}")
    for extra in sorted(set(values) - set(spec)):
        print(f"  {extra:<22}           NOT IN TEMPLATE")
        fails += 1
    return fails


def main() -> None:
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    client, name = Path(sys.argv[1]), sys.argv[2]
    spec = read_template(client, name)
    total = sum(check(spec, Path(p)) for p in sys.argv[3:])
    print(f"\n{'PASS' if total == 0 else f'FAIL: {total} field(s)'}")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
