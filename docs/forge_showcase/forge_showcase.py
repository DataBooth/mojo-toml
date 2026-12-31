# /// script
# requires-python = ">=3.11"
# dependencies = ["marimo"]
# ///
"""DataBooth Mojo Forge showcase — companion to the Mojo 1.3 + Forge migration blog."""

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="DataBooth Mojo Forge Showcase")


@app.cell
def _():
    import marimo as mo
    import subprocess
    import tempfile
    import textwrap
    from pathlib import Path

    return Path, mo, subprocess, tempfile, textwrap


@app.cell
def _(Path, subprocess, tempfile, textwrap):
    def run_mojo(source: str, *, timeout: float = 60.0) -> tuple[str, str, int]:
        """Compile and run a Mojo snippet in this showcase pixi env.

        Returns (stdout, stderr, returncode).
        """
        cleaned = textwrap.dedent(source).strip() + "\n"
        root = Path(__file__).resolve().parent
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".mojo",
            prefix="showcase_",
            dir=root,
            delete=False,
        ) as fh:
            fh.write(cleaned)
            path = Path(fh.name)
        try:
            proc = subprocess.run(
                ["pixi", "run", "mojo", str(path)],
                cwd=root,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            return proc.stdout, proc.stderr, proc.returncode
        finally:
            path.unlink(missing_ok=True)

    def panel(mo, title: str, blurb: str, source: str, install: str):
        """Render a library demo: prose, install line, source, and live output."""
        stdout, stderr, code = run_mojo(source)
        ok = code == 0
        out = stdout if ok else (stderr or stdout or f"(exit {code})")
        status = mo.callout(
            mo.md("**Ran successfully on Mojo 1.3 via Forge packages.**" if ok else f"**Run failed** (exit {code})."),
            kind="success" if ok else "danger",
        )
        return mo.vstack(
            [
                mo.md(f"## {title}\n\n{blurb}"),
                mo.md(f"```bash\n{install}\n```"),
                mo.hstack(
                    [
                        mo.vstack(
                            [
                                mo.md("#### Mojo source"),
                                mo.ui.code_editor(
                                    value=textwrap.dedent(source).strip(),
                                    language="python",  # closest highlight; Mojo not always listed
                                    disabled=True,
                                ),
                            ],
                            gap=0.4,
                        ),
                        mo.vstack(
                            [
                                mo.md("#### Live output"),
                                mo.ui.code_editor(
                                    value=out.rstrip() or "(no output)",
                                    language="text",
                                    disabled=True,
                                ),
                            ],
                            gap=0.4,
                        ),
                    ],
                    gap=1,
                    widths="equal",
                    wrap=True,
                ),
                status,
            ],
            gap=0.75,
        )

    return panel, run_mojo


@app.cell
def _(mo):
    mo.md(
        r"""
# DataBooth on Mojo Forge 🔥

Companion notebook to the [Mojo 1.3 + Forge migration blog](../BLOG_MOJO_1_3_FORGE.md).

Five pure-Mojo libraries, each at **v0.10.0**, installed from
[`https://forge.mojolang.org`](https://forge.mojolang.org) into this folder’s
`pixi` environment. Every panel below **writes a temporary `.mojo` file**, runs
it with the real compiler, and shows stdout beside the source.

```toml
channels = [
  "https://conda.modular.com/max",
  "conda-forge",
  "https://forge.mojolang.org",  # last on purpose
]
```
"""
    )
    return


@app.cell
def _(mo, panel):
    toml_src = r'''
from toml import parse, to_toml

def main() raises:
    var doc = parse("""
name = "mojo-toml"
version = "0.10.0"

[features]
forge = true
tests = 167
""")
    print("name   :", doc["name"].as_string())
    print("version:", doc["version"].as_string())
    var feats = doc["features"].as_table()
    print("forge  :", feats["forge"].as_bool())
    print("tests  :", feats["tests"].as_int())
    print("--- round-trip ---")
    print(to_toml(doc))
'''
    panel(
        mo,
        title="mojo-toml",
        blurb="Native **TOML 1.0** parser and writer. Typed access via `.as_*()`; full round-trip.",
        source=toml_src,
        install="pixi add mojo-toml\n# from toml import parse, to_toml",
    )



@app.cell
def _(mo, panel):
    ini_src = r'''
from ini import parse, to_ini

def main() raises:
    var cfg = parse("""
[database]
host = localhost
port = 5432

[app]
debug = true
""")
    print("host :", cfg["database"]["host"])
    print("port :", cfg["database"]["port"])
    print("debug:", cfg["app"]["debug"])
    print("--- to_ini ---")
    print(to_ini(cfg))
'''
    panel(
        mo,
        title="mojo-ini",
        blurb="**INI** parse/write with nested `Dict[String, Dict[String, String]]` — simple and fast.",
        source=ini_src,
        install="pixi add mojo-ini\n# from ini import parse, to_ini",
    )



@app.cell
def _(mo, panel):
    dotenv_src = r'''
from dotenv import dotenv_values
from std.pathlib import Path

def main() raises:
    var path = Path("/tmp/databooth-showcase.env")
    path.write_text("""
APP=databooth
ENV=forge
GREETING=hello-${APP}
""")
    var vals = dotenv_values(String(path))
    print("APP     :", vals["APP"])
    print("ENV     :", vals["ENV"])
    print("GREETING:", vals["GREETING"])
'''
    panel(
        mo,
        title="mojo-dotenv",
        blurb="**python-dotenv**-compatible `.env` loading with `${VAR}` expansion — twelve-factor friendly.",
        source=dotenv_src,
        install="pixi add mojo-dotenv\n# from dotenv import dotenv_values, load_dotenv",
    )



@app.cell
def _(mo, panel):
    yaml_src = r'''
from yaml import parse

def main() raises:
    var doc = parse("""
service: api
replicas: 3
metadata:
  team: databooth
  forge: true
""")
    print("service :", doc.get("service").as_string())
    print("replicas:", doc.get("replicas").as_int())
    var meta = doc.get("metadata")
    print("team    :", meta.get("team").as_string())
    print("forge   :", meta.get("forge").as_bool())
'''
    panel(
        mo,
        title="mojo-yaml",
        blurb="YAML Lite via `YamlValue` — use `.get(key)` then `.as_string()` / `.as_int()` / …",
        source=yaml_src,
        install="pixi add mojo-yaml\n# from yaml import parse",
    )



@app.cell
def _(mo, panel):
    chart_src = r'''
from asciichart import plot
from std.collections import List
from std.math import sin, pi

def main() raises:
    var series = List[Float64]()
    for i in range(40):
        var t = Float64(i) / 40.0 * 2.0 * pi
        series.append(sin(t) * 2.0 + 2.5)
    print(plot(series))
'''
    panel(
        mo,
        title="mojo-asciichart",
        blurb="Terminal **ASCII charts** — great for logs, CLIs, and notebooks that still love plain text.",
        source=chart_src,
        install="pixi add mojo-asciichart\n# from asciichart import plot",
    )



@app.cell
def _(mo):
    mo.md(
        r"""
---

## How this notebook runs Mojo

1. Each demo cell builds a short Mojo program as a string.
2. `run_mojo` writes it to a temp file beside this notebook.
3. `pixi run mojo <file>` uses **this directory’s** environment — Mojo **1.3** plus the five Forge packages.
4. Stdout is shown next to the source (stderr on failure).

```bash
cd docs/forge_showcase
pixi install
pixi run notebook          # marimo edit
pixi run run               # marimo run (app mode)
pixi run export-html       # static HTML snapshot
```

See also the thematic blog: [BLOG_MOJO_1_3_FORGE.md](../BLOG_MOJO_1_3_FORGE.md) and the
operator hand-off: [FORGE_MIGRATION_HANDOFF.md](../FORGE_MIGRATION_HANDOFF.md).
"""
    )
    return


@app.cell
def _(mo, run_mojo):
    # Environment probe for the footer
    out, err, code = run_mojo(
        """
def main():
    print("ready")
"""
    )
    mo.callout(
        mo.md(
            f"**Environment:** Mojo + Forge packages via local `pixi.toml` · "
            f"probe exit `{code}` · `{out.strip() or err.strip()}`"
        ),
        kind="neutral",
    )
    return


if __name__ == "__main__":
    app.run()
