"""Regenerate docs/CONNECTORS.md from the connector modules' docstrings."""
import ast
import pathlib
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from jobmesh.connectors import REGISTRY  # noqa: E402

HEADER = (ROOT / "docs" / "CONNECTORS.md").read_text().split("## Index")[0]


def main() -> None:
    cfg = yaml.safe_load((ROOT / "config/companies.yaml").read_text())
    src = yaml.safe_load((ROOT / "config/sources.yaml").read_text())
    req: dict[str, list[str]] = {}
    for grp in ("required_ats", "required_boards"):
        for p in src[grp]:
            if p.get("connector"):
                req.setdefault(p["connector"], []).append(p["name"])
    bonus = {p["connector"] for p in src.get("bonus_sources", []) if p.get("connector")}
    rows = []
    for plat, cls in sorted(REGISTRY.items()):
        mod = cls.__module__.split(".")[-1]
        doc = ast.get_docstring(ast.parse((ROOT / f"jobmesh/connectors/{mod}.py").read_text())) or ""
        covers = ", ".join(req.get(plat, [])) or ("bonus source" if plat in bonus else "—")
        rows.append((plat, mod, doc.strip(), len(cfg.get(plat) or []), covers))
    out = [HEADER.rstrip(), "", "## Index", "",
           "| Connector | Required platform(s) | Boards configured |", "|---|---|---|"]
    out += [f"| [`{p}`](#{p}) | {c} | {n} |" for p, _, _, n, c in rows]
    out.append("")
    for p, mod, doc, n, c in rows:
        out += [f"## {p}", "", f"- **Module:** `jobmesh/connectors/{mod}.py`",
                f"- **Covers:** {c}",
                f"- **Boards configured:** {n} (key `{p}:` in `config/companies.yaml`)", ""]
        if doc:
            out += [doc, ""]
    (ROOT / "docs" / "CONNECTORS.md").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
