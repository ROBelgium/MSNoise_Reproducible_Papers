"""Generate docs/examples_index.rst from registry.yaml (examples/).

Run by docs/conf.py before each build, or by hand:
``python scripts/gen_examples_index.py``.
"""
import pathlib

import yaml

ROOT = pathlib.Path(__file__).parent.parent
OUT = ROOT / "docs" / "examples_index.rst"
REPO = "https://github.com/ROBelgium/MSNoise_Reproducible_Papers/tree/main/examples"


def main():
    registry = yaml.safe_load((ROOT / "registry.yaml").read_text(encoding="utf-8"))
    examples = registry.get("examples") or []
    lines = [
        "Examples",
        "========",
        "",
        "Case studies, small tests and tutorial data that are not paper",
        "reproductions. Each folder holds a ``project_recommended.yaml``",
        "(``msnoise db init --from-yaml``), a ``meta.yaml`` and a README.",
        "Examples of kind *test* run end to end every week against MSNoise",
        "master and must match their ``expected_dvv.csv``.",
        "",
    ]
    if not examples:
        lines.append("*None yet.*")
    else:
        lines += [
            ".. list-table::",
            "   :header-rows: 1",
            "   :widths: 30 10 20 40",
            "",
            "   * - Example",
            "     - Kind",
            "     - Network",
            "     - Description",
        ]
        for e in examples:
            run = (e.get("projects") or [{}])[0]
            desc = e.get("short_description", "")
            if run.get("result"):
                desc += f" — *{run['result']}*"
            lines += [
                f"   * - `{e['title']} <{REPO}/{e['id']}>`_",
                f"     - {e.get('kind', '').replace('_', ' ')}",
                f"     - {e.get('network', '')} — {e.get('region', '')}",
                f"     - {desc}",
            ]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Written {OUT} ({len(examples)} examples)")


if __name__ == "__main__":
    main()
